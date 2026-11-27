"""Place OCC assembly definitions once and reference them throughout the site."""
from collections import Counter
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.XCAFApp import XCAFApp_Application
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType
from OCP.IFSelect import IFSelect_ReturnStatus
from geometry import location

def export_site(assemblies,layout,dest):
    string=TCollection_ExtendedString
    app=XCAFApp_Application.GetApplication_s()
    doc=TDocStd_Document(string('XmlOcaf'))
    app.NewDocument(string('MDTV-XCAF'),doc)
    app.InitDocument(doc)
    XCAFDoc_DocumentTool.SetLengthUnit_s(doc,.001)
    tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    def named(node,name):
        TDataStd_Name.Set_s(node,string(name))
        return node
    root=named(tree.NewShape(),dest.stem)
    units={}
    for name,a in assemblies.items():
        unit=named(tree.NewShape(),name)
        units[name]=unit
        for s in a.children:
            # The prototype holds the trimmed B-rep at its local equipment pose.
            part=named(tree.NewShape(),s.label)
            tree.SetShape(part,s.wrapped)
            colors.SetColor(part,s.color.wrapped,XCAFDoc_ColorType.XCAFDoc_ColorGen)
            named(tree.AddComponent(unit,part,TopLoc_Location()),s.label)
    counts=Counter()
    for name,p in layout:
        counts[name]+=1
        label=tree.AddComponent(root,units[name],location(p,(0,0,0)).wrapped)
        named(label,f'{name} {counts[name]:02d}')
    tree.UpdateAssemblies()
    writer=STEPCAFControl_Writer()
    writer.SetNameMode(True)
    writer.SetColorMode(True)
    assert writer.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
    assert writer.Write(str(dest))==IFSelect_ReturnStatus.IFSelect_RetDone
