using ColossalFramework.Packaging;
using UnityEngine;
using Asset=ColossalFramework.Packaging.Package.Asset;
using Kind=ColossalFramework.Packaging.Package.AssetType;

internal static partial class Pack
{
    internal const string Commercial="WL1200";

    // 基础版全生物群系通用广场喷泉、花坛绿化、长椅与路灯（零工坊及 DLC 依赖，总数 <= 64）。
    internal static readonly string[] CommercialPropNames=
        {"Large Fountain","Small Fountain","Flowerbed 02","High Flower Pot 01","High Flower Pot 02","High Flower Pot 03","High Bench","StreetLamp01 1"};
    internal static readonly string[] CommercialTreeNames=
        {"Bush01","Flower Tree 01","Flower Tree 02","Flower Tree 03"};

    static void CommercialAtlas(PackageWriter w)
    {
        var png=File.ReadAllBytes("commercial/thumb.png");
        w.Write("Generated Atlas ("+Commercial+"_Data)");
        w.Write(png.Length); w.Write(png);
        w.Write("UI/Default UI Shader"); w.Write(2);
        w.Write(6);
        void Sprite(string name,int x,int y,int width=109,int height=100)
        {
            w.Write(x/512f); w.Write(y/512f); w.Write(width/512f); w.Write(height/512f);
            w.Write(name);
        }
        Sprite("thumb",0,149);
        Sprite("thumbDisabled",111,251);
        Sprite("thumbFocused",0,251);
        Sprite("thumbHovered",0,353);
        Sprite("thumbPressed",111,149);
        Sprite("tooltip",0,0,492,147);
    }

    static Asset CommercialMaterial(Package p,string prefix)
    {
        var maps=new Dictionary<string,Asset>();
        foreach (var (slot,suffix) in new[]{("_MainTex","d"),("_XYSMap","XYS"),("_ACIMap","ACI")})
            maps[slot]=Texture(p,prefix+slot,File.ReadAllBytes($"commercial/{prefix}_{suffix}.png"),suffix!="d");
        return Add<Material>(p,prefix+"Material",Kind.Material,w=>{
            w.Write("Custom/Buildings/Building/Default");
            w.Write(maps.Count+2);
            w.Write(0); w.Write("_Color"); w.Write(new Color(1,1,1,1));
            w.Write(1); w.Write("_FloorParams"); w.Write(new Vector4(0,4.5f,4.25f,36));
            foreach (var (slot,map) in maps)
            {
                w.Write(3); w.Write(slot); w.Write(false); w.Write(map);
            }
        });
    }

    static void CommercialProps(PackageWriter w)
    {
        var items=new List<(string prop,string tree,Vector3 pos,float angle)>();
        void Prop(string name,float x,float y,float z,float angle=0)=>items.Add((name,"",new Vector3(x,y,z),angle));
        void Tree(string name,float x,float y,float z)=>items.Add(("",name,new Vector3(x,y,z),0));
        // Unity 坐标系：+Z 为临街正面，-Z 为背街面，Y 为高度。
        // 中央大喷泉水池焦点。
        Prop("Large Fountain",0,.58f,58.5f);
        foreach (int s in new[]{-1,1})
        {
            // 临街前广场四座阶梯花坛内的原版花圃、开花乔木与灌木。
            Prop("Flowerbed 02",s*23.5f,.80f,58.5f,90);
            Prop("Flowerbed 02",s*48.5f,.80f,58.5f,90);
            Tree("Flower Tree 01",s*23.5f,.86f,58.6f);
            Tree("Flower Tree 02",s*48.5f,.86f,58.6f);
            foreach (float x in new[]{17.2f,29.8f,42.2f,54.8f})
                Tree("Bush01",s*x,.82f,58.5f);
            // 入口花钵台座、主入口两侧与喷泉广场花钵。
            Prop("High Flower Pot 01",s*19.5f,.74f,50.2f);
            Prop("High Flower Pot 02",s*16.8f,.18f,46.2f);
            Prop("High Flower Pot 03",s*6.2f,.18f,58.5f);
            // 喷泉广场、步行道口与内广场休息长椅。
            Prop("High Bench",s*9.2f,.18f,58.5f,s>0?90:270);
            Prop("High Bench",s*36.0f,.18f,58.2f);
            Prop("High Bench",s*28.0f,.18f,49.0f);
            Prop("High Bench",s*44.0f,.18f,49.0f);
            // 前广场临街与内侧双排夜灯。
            foreach (float x in new[]{11.5f,36.0f,60.0f})
                Prop("StreetLamp01 1",s*x,.18f,62.0f);
            foreach (float x in new[]{24.0f,48.0f})
                Prop("StreetLamp01 1",s*x,.18f,52.5f);
            // 背街两侧花坛与夜灯（中央留出货运装卸通道）。
            Prop("Flowerbed 02",s*38.5f,.80f,-58.2f,90);
            Tree("Flower Tree 03",s*38.5f,.86f,-58.2f);
            foreach (float x in new[]{28.5f,48.5f})
                Tree("Bush01",s*x,.82f,-58.2f);
            Prop("StreetLamp01 1",s*19.0f,.18f,-61.5f);
            // 4F 商业裙房前观景露台花园与景观小喷泉。
            Prop("Flowerbed 02",s*32.0f,18.66f,37.2f,90);
            Tree("Flower Tree 01",s*23.0f,18.72f,37.2f);
            Tree("Flower Tree 02",s*41.0f,18.72f,37.2f);
            Prop("Small Fountain",s*13.5f,18.18f,37.2f);
        }
        // 中央屋面中庭花园灌木。
        Tree("Bush01",0,18.72f,18.0f);
        Tree("Bush01",0,18.72f,31.0f);
        if (items.Count>64) throw new InvalidOperationException("装饰物数量超过游戏 64 上限");
        w.Write(items.Count);
        foreach (var (prop,tree,pos,angle) in items)
        {
            w.Write(prop); w.Write(tree); w.Write(pos); w.Write(angle); w.Write(100); w.Write(true);
        }
    }

    static void WriteCommercial(Package p)
    {
        var info=new MeshArea();
        var mesh=Model(p,"main","MallMesh",out int tris,info,"commercial");
        var coarse=Model(p,"lod","MallLODMesh",out int lodTris,new MeshArea(),"commercial");
        var mat=CommercialMaterial(p,Commercial);
        var far=CommercialMaterial(p,"LOD");
        void Render(PackageWriter w,Asset geometry,Asset material)
        {
            Header(w,typeof(MeshFilter)); w.Write(geometry);
            Header(w,typeof(MeshRenderer)); w.Write(1); w.Write(material);
        }
        var lod=Add<GameObject>(p,"MallLOD",Kind.Object,w=>{
            ObjectStart(w,2,BuildingsLayer); Render(w,coarse,far);
        });
        var gen=Add<BuildingInfoGen>(p,Commercial+"_Gen",Kind.Object,w=>
            Fields<BuildingInfoGen>(w,("m_size",new Vector3(127,152,127)),
                ("m_min",new Vector3(-63.5f,0,-63.5f)),("m_max",new Vector3(63.5f,152,63.5f)),
                ("m_baseArea",new Vector2[]{new(-63.5f,-63.5f),new(-63.5f,63.5f),new(63.5f,63.5f),new(63.5f,-63.5f)}),
                ("m_baseNormals",new Vector2[]{new(-1,0),new(0,1),new(1,0),new(0,-1)}),
                ("m_triangleArea",info.Surface),("m_uvmapArea",info.UV),
                ("m_walkLevel",Array.Empty<float>()),("m_heights",Array.Empty<float>())));
        var obj=Add<GameObject>(p,Commercial+"_Data",Kind.Object,w=>{
            ObjectStart(w,4,BuildingsLayer); Render(w,mesh,mat);
            Header(w,typeof(BuildingInfo));
            Fields<BuildingInfo>(w,("m_class","High Commercial - Level3"),("m_generatedInfo",gen),
                ("m_lodObject",lod),("m_placementStyle",ItemClass.Placement.Manual),
                ("m_placementMode",BuildingInfo.PlacementMode.Roadside),
                ("m_zoningMode",BuildingInfo.ZoningMode.NotZoning),("m_cellWidth",16),("m_cellLength",16),
                ("m_AssetEditorTemplate",false),("m_flattenTerrain",true),("m_fullPavement",true),("m_useColorVariations",false),
                ("m_Atlas",(Action<PackageWriter>)CommercialAtlas),
                ("m_Thumbnail","thumb"),("m_InfoTooltipThumbnail","tooltip"),("m_paths",(Action<PackageWriter>)(r=>r.Write(0))),
                ("m_props",(Action<PackageWriter>)CommercialProps));
            Header(w,typeof(CommercialBuildingAI)); w.Write(0);
        });
        var photo=Texture(p,Commercial+"_Snapshot",File.ReadAllBytes("commercial/snapshot.png"));
        Metadata(p,Commercial,obj,photo,false,"武林 · 天廊汇",tris,lodTris);
    }
}
