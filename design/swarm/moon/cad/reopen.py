"""Reopen STEP through XCAF and validate unique component definitions and every location."""
from collections import Counter
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.IFSelect import IFSelect_ReturnStatus
from build123d import Compound

def reopened(path,layout,expected):
    doc=TDocStd_Document(TCollection_ExtendedString('XmlXCAF'))
    reader=STEPCAFControl_Reader()
    assert reader.ReadFile(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone and reader.Transfer(doc)
    st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    roots=TDF_LabelSequence();st.GetFreeShapes(roots);assert roots.Length()==1
    nodes=TDF_LabelSequence();st.GetComponents_s(roots.Value(1),nodes,False)
    assert nodes.Length()==len(layout)
    seen={};total=0
    for k,(key,xyz) in enumerate(layout,1):
        node=nodes.Value(k);ref=TDF_Label();assert st.GetReferredShape_s(node,ref)
        # Product identities may be shared by many equipment placements.
        tag=(ref.Father().Tag(),ref.Tag())
        if tag not in seen:
            part=Compound(st.GetShape_s(ref))
            solids=part.solids()
            assert all(s.is_valid for s in solids),key
            seen[tag]=(key,len(solids))
        actual,count=seen[tag];assert actual==key and count==expected[key],(key,actual,count)
        v=st.GetLocation_s(node).Transformation().TranslationPart()
        assert max(abs(t*1000-v.Coord(i)) for i,t in enumerate(xyz,1))<.005
        total+=count
    return total
