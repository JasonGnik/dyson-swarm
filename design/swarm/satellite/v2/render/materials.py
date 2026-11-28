"""Cycles finishes on the CAD masters. Length scales here are visual finish parameters."""
import bpy


def finish(spec, texture=None):
    name = spec['name']
    pbr = spec['pbrMetallicRoughness']
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get('Principled BSDF')
    def value(key, val):
        shader.inputs[key].default_value = val
    value('Base Color', pbr['baseColorFactor'])
    value('Metallic', pbr['metallicFactor'])
    value('Roughness', pbr['roughnessFactor'])
    coords = nodes.new('ShaderNodeTexCoord')

    def noise(socket, freq, detail):
        n = nodes.new('ShaderNodeTexNoise')
        link(socket, n.inputs['Vector'])
        n.inputs['Scale'].default_value = freq
        n.inputs['Detail'].default_value = detail
        return n.outputs['Fac']

    def stretch(scales):
        n = nodes.new('ShaderNodeVectorMath')
        n.operation = 'MULTIPLY'
        link(coords.outputs['Generated'], n.inputs[0])
        n.inputs[1].default_value = scales
        return n.outputs['Vector']

    def bump(height, strength, distance):
        b = nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = strength
        b.inputs['Distance'].default_value = distance
        link(height, b.inputs['Height'])
        link(b.outputs[0], shader.inputs['Normal'])

    def ramp(socket, low, high, slot):
        r = nodes.new('ShaderNodeValToRGB')
        for e, c in zip(r.color_ramp.elements, (low, high)):
            e.color = (*c, 1)
        link(socket, r.inputs[0])
        link(r.outputs[0], shader.inputs[slot])

    if texture:
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = texture
        link(coords.outputs['UV'], tex.inputs['Vector'])
        link(tex.outputs['Color'], shader.inputs['Base Color'])
    if any(s in name for s in ('aluminium','titanium','steel','copper')):
        value('Anisotropic', .62)
        f = noise(stretch((4, 210, 190)), 2, 2)
        ramp(f, (.15,)*3, (.43,)*3, 'Roughness')
        bump(f, .09, .000014)
    elif 'Quilted' in name:
        f = noise(coords.outputs['Generated'], 14, 2.8)
        bump(f, .36, .00065)
        ramp(f, (.40,.17,.027), (.95,.62,.19), 'Base Color')
    elif 'carbon' in name:
        coords_in = stretch((1,1,5))
        waves = []
        for axis in ('DIAGONAL','Z'):
            w = nodes.new('ShaderNodeTexWave')
            w.bands_direction = axis
            w.inputs['Scale'].default_value = 24
            link(coords_in,w.inputs['Vector'])
            waves.append(w.outputs['Fac'])
        mix = nodes.new('ShaderNodeMath')
        mix.operation = 'MULTIPLY'
        for i, output in enumerate(waves): link(output, mix.inputs[i])
        ramp(mix.outputs[0], (.012,.019,.021), (.071,.089,.09), 'Base Color')
        bump(mix.outputs[0], .14, .000035)
        value('Coat Weight', .26)
    elif name=='Black solar cell':
        value('Base Color',(.018,.039,.098,1))
        value('Metallic',.46)
        wave=nodes.new('ShaderNodeTexWave')
        wave.bands_direction='Y';wave.inputs['Scale'].default_value=35
        link(coords.outputs['Generated'],wave.inputs['Vector'])
        ramp(wave.outputs['Fac'],(.014,.031,.080),(.024,.049,.107),'Base Color')
    elif 'PV' in name:
        if not texture:
            value('Transmission Weight',.94)
            value('Base Color',(.74,.86,.98,1))
            value('Metallic',0)
            value('Roughness',.18)
        value('Coat Weight', .8)
        value('Coat Roughness', .14)
        value('Coat IOR', 1.50)
    elif 'radiator' in name:
        value('Base Color', (.76,.80,.79,1))
        bump(noise(coords.outputs['Generated'], 230, 2), .09, .000012)
    elif name == 'Solder mask':
        value('Coat Weight', .40)
        value('Coat Roughness', .29)
    return mat


def thermal(original, rgb):
    mat = original.copy()
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Emission Color'].default_value = (*rgb, 1)
    shader.inputs['Emission Strength'].default_value = .36
    return mat
