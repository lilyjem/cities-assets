using System;
using System.Collections.Generic;
using ColossalFramework;
using ColossalFramework.Math;
using ICities;
using UnityEngine;

namespace Yanan109
{
    public sealed class Mod : IUserMod
    {
        public string Name => "上海 · 延安东路立交 PM109";
        public string Description => "右行城市实尺放置测试版。Ctrl+Shift+J 开关，P 定位，R 旋转，Ctrl+Enter 确认。";
    }

    public sealed class Loading : LoadingExtensionBase
    {
        Controller controller;
        public override void OnLevelLoaded(LoadMode mode)
        {
            if (mode!=LoadMode.NewGame && mode!=LoadMode.LoadGame && mode!=LoadMode.NewGameFromScenario) return;
            controller=new GameObject("Yanan109").AddComponent<Controller>();
        }
        public override void OnLevelUnloading()
        {
            if (controller!=null)
            {
                controller.Unload();
                UnityEngine.Object.Destroy(controller.gameObject);
            }
            SavedPier.Current=null;
        }
    }

    internal sealed class Controller : MonoBehaviour
    {
        List<Link> links;
        volatile bool busy,unloaded;
        volatile string message="请将镜头对准平整空地，按 P 锁定画面中心。";
        volatile Placement last;
        volatile Plan candidate;
        volatile bool checkedSite;
        bool visible;
        int angle;
        Anchor displayed;
        GameObject pier;

        void Start() { links=Link.Read(); }

        internal void Unload()
        {
            unloaded=true;
            if (pier!=null) Destroy(pier);
        }

        void RefreshPier()
        {
            Anchor a=SavedPier.Current;
            if (displayed==a) return;
            if (pier!=null) Destroy(pier);
            displayed=a;
            if (a==null) return;
            try
            {
                pier=new GameObject("PM109");
                pier.AddComponent<Pier>().Load(a);
            }
            catch (Exception e)
            {
                if (pier!=null) Destroy(pier);
                message="龙柱显示失败，路网已保留。"+e.Message;
                Debug.LogException(e);
            }
        }

        void Queue(Action action)
        {
            busy=true;
            try
            {
                Singleton<SimulationManager>.instance.AddAction(() => {
                    try { if (!unloaded) action(); }
                    catch (Exception e)
                    {
                        checkedSite=false;
                        message=e.Message;
                        Debug.LogWarning("[Yanan109] "+e);
                    }
                    finally { busy=false; }
                });
            }
            catch (Exception e) { busy=false; message=e.Message; }
        }

        void Preview(Vector3 center)
        {
            checkedSite=false;
            var plan=new Plan(links,center,Quaternion.Euler(0,angle,0));
            candidate=plan;
            message="正在检查空地、道路和水面…";
            Queue(() => {
                plan.Check();
                checkedSite=true;
                message="可放置。Ctrl+Enter 免费建造整座立交，请先保存副本。";
            });
        }

        void Update()
        {
            RefreshPier();
            if (busy || unloaded) return;
            if (SavedPier.Current!=null && Time.frameCount%120==0)
            {
                Queue(() => {
                    Anchor a=SavedPier.Current;
                    if (a!=null && !a.Exists()) { SavedPier.Current=null; last=null; }
                });
                return;
            }
            bool ctrl=Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl);
            bool shift=Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            if (ctrl && shift && Input.GetKeyDown(KeyCode.J)) visible=!visible;
            if (!visible || Input.GetKeyDown(KeyCode.Escape))
            {
                visible=false;
                candidate=null;
                checkedSite=false;
                return;
            }
            if (ctrl && Input.GetKeyDown(KeyCode.Backspace) && last!=null)
            {
                Queue(() => {
                    last.Remove(true);
                    SavedPier.Current=null;
                    last=null;
                    message="本次放置已撤销。";
                });
                return;
            }
            if (SavedPier.Current!=null)
            {
                if (last==null) message="此存档已有延安东路立交。读档后不能整座撤销。";
                return;
            }
            if (Input.GetKeyDown(KeyCode.P))
            {
                var cam=Camera.main;
                if (cam==null) { message="未找到城市相机"; return; }
                Ray ray=cam.ViewportPointToRay(new Vector3(.5f,.5f,0));
                Vector3 center;
                if (Singleton<TerrainManager>.instance.RayCast(new Segment3(ray.origin,ray.GetPoint(30000)),out center))
                {
                    center.y=Singleton<TerrainManager>.instance.SampleRawHeightSmooth(center);
                    Preview(center);
                }
                else { candidate=null; checkedSite=false; message="请将镜头对准地面"; }
            }
            else if (candidate!=null && Input.GetKeyDown(KeyCode.R))
            {
                angle=(angle+(shift ? 345 : 15))%360;
                Preview(candidate.Center);
            }
            else if (ctrl && Input.GetKeyDown(KeyCode.Return) && checkedSite && candidate!=null)
            {
                Plan plan=candidate;
                checkedSite=false;
                Queue(() => {
                    var placement=new Placement();
                    placement.Build(plan);
                    last=placement;
                    SavedPier.Current=placement.Marker(plan);
                    candidate=null;
                    message="已放置。接路前可用 Ctrl+Backspace 撤销。";
                });
            }
        }

        void OnGUI()
        {
            if (!visible) return;
            var plan=candidate;
            var cam=Camera.main;
            if (plan!=null && cam!=null && Event.current.type==EventType.Repaint)
            {
                var matrix=GUI.matrix;
                var old=GUI.color;
                foreach (Link link in plan.Links)
                {
                    Vector3 a=cam.WorldToScreenPoint(plan.Point(link.A)),b=cam.WorldToScreenPoint(plan.Point(link.B));
                    if (a.z<=0 || b.z<=0) continue;
                    Vector2 p=new Vector2(a.x,Screen.height-a.y),d=new Vector2(b.x-a.x,a.y-b.y);
                    GUI.color=checkedSite ? (link.Type=="G" ? Color.white : link.Type=="H" ? Color.cyan : Color.yellow) : Color.red;
                    GUIUtility.RotateAroundPivot(Mathf.Atan2(d.y,d.x)*Mathf.Rad2Deg,p);
                    GUI.DrawTexture(new Rect(p.x,p.y,d.magnitude,2),Texture2D.whiteTexture);
                    GUI.matrix=matrix;
                }
                GUI.color=old;
            }
            GUI.Box(new Rect(20,82,495,127),"上海 · 延安东路立交    |    "+angle+"°    |    右行测试版");
            GUI.Label(new Rect(32,108,472,96),
                "P 锁定画面中心    R 旋转 15°    Shift+R 反转    Esc 取消\n"+
                "Ctrl+Enter 确认放置    Ctrl+Backspace 撤销本次放置\n"+
                (busy ? "正在处理…" : message));
        }
    }
}
