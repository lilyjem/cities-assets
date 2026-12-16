using System;
using System.IO;
using ICities;
using UnityEngine;
using ColossalFramework;

namespace Yanan109
{
    internal sealed class Anchor
    {
        internal Vector3 Center,Point;
        internal Quaternion Rotation;
        internal ushort Id;
        internal uint Build;
        internal bool Exists()
        {
            var net=Singleton<NetManager>.instance;
            if (Id==0 || Id>=net.m_nodes.m_buffer.Length) return false;
            var n=net.m_nodes.m_buffer[Id];
            return (n.m_flags & NetNode.Flags.Created)!=0 && n.m_buildIndex==Build &&
                (n.m_position-Point).sqrMagnitude<1;
        }
    }

    public sealed class SavedPier : SerializableDataExtensionBase
    {
        const string Key="Yanan109.Pier.1";
        internal static volatile Anchor Current;
        static Vector3 Vec(BinaryReader r) => new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        static void Write(BinaryWriter w,Vector3 v) { w.Write(v.x); w.Write(v.y); w.Write(v.z); }

        public override void OnLoadData()
        {
            Current=null;
            try
            {
                var data=serializableDataManager.LoadData(Key);
                if (data==null || data.Length!=34) return;
                using (var reader=new BinaryReader(new MemoryStream(data)))
                    Current=new Anchor { Id=reader.ReadUInt16(),Build=reader.ReadUInt32(),
                        Center=Vec(reader),Point=Vec(reader),Rotation=Quaternion.Euler(0,reader.ReadSingle(),0) };
            }
            catch (Exception e) { Debug.LogException(e); }
        }

        public override void OnSaveData()
        {
            var a=Current;
            if (a==null) { serializableDataManager.EraseData(Key); return; }
            using (var buffer=new MemoryStream())
            using (var writer=new BinaryWriter(buffer))
            {
                writer.Write(a.Id);
                writer.Write(a.Build);
                Write(writer,a.Center);
                Write(writer,a.Point);
                writer.Write(a.Rotation.eulerAngles.y);
                serializableDataManager.SaveData(Key,buffer.ToArray());
            }
        }
    }

    internal sealed class Pier : MonoBehaviour
    {
        readonly Material[] finishes=new Material[4];
        Mesh mesh;
        internal void Load(Anchor a)
        {
            transform.position=a.Center;
            transform.rotation=a.Rotation;
            Shader shader=Shader.Find("Standard") ?? Shader.Find("Diffuse") ?? Shader.Find("Legacy Shaders/Diffuse");
            if (shader==null) throw new InvalidOperationException("龙柱着色器缺失");
            Color[] colors={new Color(.69f,.74f,.8f),new Color(1,.69f,.18f),new Color(.73f,.73f,.70f),Color.black};
            for (int i=0;i<4;i++)
            {
                var mat=finishes[i]=new Material(shader);
                mat.color=colors[i];
                if (i<2 && mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic",.43f);
            }
            var vertices=new System.Collections.Generic.List<Vector3>();
            var indices=new System.Collections.Generic.List<int>[4];
            for (int i=0;i<4;i++) indices[i]=new System.Collections.Generic.List<int>();
            using (var r=new BinaryReader(typeof(Pier).Assembly.GetManifestResourceStream("Pier.bin")))
            {
                int parts=r.ReadInt32();
                for (int p=0;p<parts;p++)
                {
                    int offset=vertices.Count,n=r.ReadInt32(),faces=r.ReadInt32();
                    for (int i=0;i<n;i++) vertices.Add(new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle()));
                    for (int i=0;i<faces;i++)
                    {
                        var dst=indices[r.ReadByte()];
                        for (int j=0;j<3;j++) dst.Add(offset+r.ReadUInt16());
                    }
                }
            }
            mesh=new Mesh { name="PM109",vertices=vertices.ToArray(),subMeshCount=4 };
            for (int i=0;i<4;i++) mesh.SetTriangles(indices[i].ToArray(),i);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
            gameObject.AddComponent<MeshRenderer>().sharedMaterials=finishes;
        }

        void OnDestroy()
        {
            if (mesh!=null) Destroy(mesh);
            foreach (var material in finishes) if (material!=null) Destroy(material);
        }
    }
}
