"""从 OSM API 返回的原始 XML 提取本项目使用的中心线。"""
import sys, xml.etree.ElementTree as ET, json, pathlib
root=ET.parse(sys.argv[1])
ways={
    'Win':['513082641:2:5'], 'Wout':['9792174:4:6'],
    'Ein':['178702243:-2:',1290456019], 'Eout':['178702239:0:2'],
    'Nin':['12262310:-10:-8'], 'Nout':['813852683:0:2'],
    'Sin':['10725667:-3:'], 'Sout':['1231065652:0:3'],
    'WE':['513082641:4:',11635146], 'EW':[47053612,513082635,'9792174:0:5'],
    'NS':['12262310:-9:',10358638,8756689], 'SN':[513087669,10358632,10358635],
    'Wsplit':[11635117,439836127], 'WN':[39839273], 'WS':[335802669,335802685,335802672],
    'Esplit':[39839107,'439836130:0:5'], 'ES':[39839275], 'EN':['439836130:4:',335802680,335802675],
    'Nsplit':[15525299,'439836128:0:7'], 'NE':[39839131], 'NW':['439836128:6:',335802694,335802691],
    'Ssplit':[39839093,1368740247], 'SW':[439836131,335802687], 'SE':[160077494,335802695],
    'Wjoin':[335802686], 'Ejoin':[160078084,178702252,178702261],
    'Njoin':[160077493,439836129], 'Sjoin':[335802664,439836132],
    'GWin':[967985512,478286980], 'GWout':[511404874,'515123442:0:9'],
    'GEin':[666886084,178702258], 'GEout':[511409188,1234244927],
    'GNin':[1068434200,521704042,1125986387,1214520075], 'GNout':[1125986369,1068434257,1068434203,40297885],
    'GSin':[511185049,1222181936,1222181935,1068434205,1068434204,511187823,1068434258,1214520072],
    'GSout':[40322293,1214520070,1068434236,509646055],
}
nodes={n.get('id'):[float(n.get('lon')),float(n.get('lat'))] for n in root.iter('node')}
network={int(w.get('id')):[nodes[n.get('ref')] for n in w.iter('nd')] for w in root.iter('way')}
out={}
for name,parts in ways.items():
    line=[]
    for source in parts:
        idx,*span=str(source).split(':')
        section=network[int(idx)]
        if span:
            section=section[slice(*(int(i) if i else None for i in span))]
        if line:
            assert section[0]==line[-1], (name,source,line[-1],section[0])
        line+=section[1:] if line else section
    out[name]=line
pathlib.Path(__file__).with_name('survey.json').write_text(json.dumps(out,indent=1)+'\n')
