using ColossalFramework.Packaging;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;
using Kind=ColossalFramework.Packaging.Package.AssetType;

internal static partial class Pack
{
    static Asset Model(Package p,string file,string key,out int triangles,MeshArea building=null,string folder="residence")
    {
        bool uvMesh=building is not null;
        using var r=new BinaryReader(File.OpenRead((uvMesh?folder+"/":"assets/")+file+".bin"));
        int count=r.ReadInt32(),indices=r.ReadInt32();
        triangles=indices/3;
        var vertices=new Vector3[count];
        var normals=new Vector3[count];
        var uv=new Vector2[count];
        var tangents=new Vector4[count];
        var colors=new Color[count];
        var faces=new int[indices];
        Vector3 Point()=>new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        for (int i=0;i<count;i++)
        {
            vertices[i]=Point();
            normals[i]=Point();
            var t=Point();
            tangents[i]=new Vector4(t.x,t.y,t.z,uvMesh?r.ReadSingle():1);
            uv[i]=uvMesh?new Vector2(r.ReadSingle(),r.ReadSingle()):new Vector2((r.ReadByte()+.5f)/4,.5f);
            colors[i]=new Color(1,1,1,1);
        }
        for (int i=0;i<indices;i++) faces[i]=r.ReadUInt16();
        if (uvMesh)
        {
            for (int i=0;i<indices;i+=3)
            {
                int a=faces[i], b=faces[i+1], c=faces[i+2];
                building.Surface+=ColossalFramework.Math.Triangle3.Area(vertices[a],vertices[b],vertices[c]);
                building.UV+=ColossalFramework.Math.Triangle2.Area(uv[a],uv[b],uv[c]);
            }
        }
        return Add<Mesh>(p,key,Kind.StaticMesh,w=>{
            w.Write(vertices); w.Write(colors); w.Write(uv); w.Write(normals); w.Write(tangents);
            w.Write(0); w.Write(0); w.Write(1); w.Write(faces);
        });
    }

    // PrefabInfo.InitializePrefab 从 GameObject.layer 读取绘制层，Layer 10 为 Props。
    const int PropsLayer=10;

    static void AddPier(Package p,Asset photo)
    {
        var mesh=Model(p,"pier","PierMesh",out int tris);
        var coarse=Model(p,"lod","PierLODMesh",out int lodTris);
        var maps=new Dictionary<string,Asset>();
        foreach (var (key,file) in new[]{("_MainTex","diffuse"),("_XYSMap","surface"),("_ACIMap","mask")})
            maps[key]=Texture(p,"Pier"+key,File.ReadAllBytes("assets/"+file+".png"),key!="_MainTex");
        var mat=Add<Material>(p,"PierMaterial",Kind.Material,w=>{
            w.Write("Custom/Props/Prop/Default"); w.Write(maps.Count+1);
            w.Write(0); w.Write("_Color"); w.Write(new Color(1,1,1,1));
            foreach (var (key,map) in maps)
            {
                w.Write(3); w.Write(key); w.Write(false); w.Write(map);
            }
        });
        void Render(PackageWriter w,Asset geometry)
        {
            Header(w,typeof(MeshFilter)); w.Write(geometry);
            Header(w,typeof(MeshRenderer)); w.Write(1); w.Write(mat);
        }
        var gen=Add<PropInfoGen>(p,"PierGen",Kind.Object,w=>
            Fields<PropInfoGen>(w,("m_size",new Vector3(20.4f,30.15f,20.4f)),
                ("m_center",new Vector3(0,15.075f,0)),("m_triangleArea",650f)));
        var lod=Add<GameObject>(p,"PierLOD",Kind.Object,w=>{
            ObjectStart(w,2,PropsLayer); Render(w,coarse);
        });
        var pier=Add<GameObject>(p,PierName+"_Data",Kind.Object,w=>{
            ObjectStart(w,3,PropsLayer); Render(w,mesh);
            Header(w,typeof(PropInfo));
            Fields<PropInfo>(w,("m_class",RoadClass),("m_generatedInfo",gen),("m_lodObject",lod),
                ("m_minScale",1f),("m_maxScale",1f),("m_useColorVariations",false),("m_createRuining",false));
        });
        Metadata(p,PierName,pier,photo,true,"延安东路 · 盘龙柱",tris,lodTris);
    }
}
