using System.Runtime.Loader;
using Mono.Cecil;

// 游戏 DLL 采用旧版 Mono 的 PE 头。仅在本进程内重写纯 IL 映像的架构标记，原文件只读。
AssemblyLoadContext.Default.Resolving += (ctx, name) => {
    if (name.Name is not ("Assembly-CSharp" or "ICities" or "UnityEngine" or "ColossalManaged")) return null;
    using var module=ModuleDefinition.ReadModule(Path.Combine(args[0],name.Name+".dll"));
    if (!module.Attributes.HasFlag(ModuleAttributes.ILOnly)) throw new InvalidDataException("预期为纯托管程序集");
    module.Architecture=TargetArchitecture.I386;
    using var bytes=new MemoryStream();
    module.Write(bytes);
    bytes.Position=0;
    return ctx.LoadFromStream(bytes);
};
Pack.Run(args.Length > 1 ? args[1] : null);
