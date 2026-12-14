"""Command line for the shared capture pipeline."""
import argparse
import json
import sys
from dataclasses import asdict
from .capture import CaptureOptions,capture_reasons
from .service import capture_with_options

def main():
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,"reconfigure"):stream.reconfigure(errors="replace")
    if len(sys.argv)>1 and sys.argv[1] in ('reprocess','complement'):return operations_main(sys.argv[1:])
    if len(sys.argv)>1 and sys.argv[1]=='design-system':return design_system_main(sys.argv[2:])
    parser=argparse.ArgumentParser(description="Captura referências visuais em sites/, com originais, estados e relatório.")
    parser.add_argument("url",help="URL HTTP ou HTTPS")
    parser.add_argument("--mode",choices=("desktop","mobile","both"),default="desktop")
    parser.add_argument("--device-name")
    parser.add_argument("--include-internal",action="store_true")
    parser.add_argument("--max-pages",type=int,default=5)
    parser.add_argument("--max-depth",type=int,default=1)
    parser.add_argument("--timeout-seconds",type=float,default=600)
    parser.add_argument("--max-states",type=int,default=20)
    parser.add_argument("--motion-mode",choices=("auto","off"),default="auto")
    parser.add_argument("--motion-seconds",type=float,default=3)
    parser.add_argument("--max-motion-frames",type=int,default=6)
    parser.add_argument("--max-motion-bytes",type=int,default=16*1024*1024)
    parser.add_argument("--parallelism",type=int,default=3,help="Contextos de captura simultâneos (1–6); 1 usa o caminho sequencial.")
    args=parser.parse_args()
    try:options=CaptureOptions(**vars(args))
    except ValueError as error:parser.error(str(error))
    print("Configuração: "+json.dumps(asdict(options),ensure_ascii=False))
    try:
        result=capture_with_options(options,log_callback=print)
        report=json.loads(result.report_path.read_text(encoding="utf-8"))
        print("Resultado: "+result.status)
        if result.output_dir:print("Pasta: "+str(result.output_dir))
        print("Relatório: "+str(result.report_path))
        for reason in capture_reasons(report):print("Limitação: "+reason)
        for pending in report["pending"]:print("Pendente: "+json.dumps(pending,ensure_ascii=False))
        print("Aceite: aguardando sua avaliação.")
        return 0 if result.output_dir else 1
    except Exception as error:
        print("Falha no download: "+str(error),file=sys.stderr);return 1
def operations_main(argv):
    from . import service
    from .busy import hold, BusyError
    from .library import item_id
    from .operations import resolve_capture,reprocess_capture,complement_capture,complement_plan,local_limits,require_material
    parser=argparse.ArgumentParser(description='Nova derivação local ou observação explícita de lacunas de uma captura registrada.')
    parser.add_argument('command',choices=('reprocess','complement'));parser.add_argument('capture_id');parser.add_argument('--timeout-seconds',type=float,default=600)
    if argv[0]=='reprocess':parser.add_argument('--operation',choices=('transform','analyze','validate'),default='analyze')
    else:
        parser.add_argument('--gap-id',action='append',required=True)
        for name in ('max-states','max-pages','max-depth','max-motion-frames','max-motion-bytes'):parser.add_argument('--'+name,type=int)
        parser.add_argument('--motion-seconds',type=float);parser.add_argument('--motion-mode',choices=('auto','off'))
    args=parser.parse_args(argv)
    try:
        source=resolve_capture(args.capture_id,sites_dir=service.SITES_DIR)
        limits={k:v for k,v in vars(args).items() if v is not None and k not in ('command','capture_id','operation','gap_id')}
        if args.command=='reprocess':local_limits(limits);require_material(source,args.operation)
        else:
            options,scope=complement_plan(source,args.gap_id,limits);print('Escopo: '+json.dumps(scope,ensure_ascii=False));print('Configuração: '+json.dumps(asdict(options),ensure_ascii=False))
    except (ValueError,TypeError) as e:parser.error(str(e))
    except FileNotFoundError as e:print(str(e),file=sys.stderr);return 1
    try:
        with hold(service.SITES_DIR.parent,['site-'+item_id(source.root.name)]):
            result=reprocess_capture(source,args.operation,sites_dir=service.SITES_DIR,limits=limits,log=print) if args.command=='reprocess' else complement_capture(source,args.gap_id,limits=limits,log=print)
        print('Resultado: '+result.status);print('Capture ID: '+result.capture_id);print('Relatório: '+str(result.report_path));print('Aceite: aguardando sua avaliação.')
        return 0 if result.output_dir else 1
    except BusyError as e:print('Captura ocupada: '+str(e),file=sys.stderr);return 2
    except Exception as e:print('Falha na operação: '+str(e),file=sys.stderr);return 1


def design_system_main(argv):
    """Optional LLM layer of a published design system. No provider is called: the user's own agent reads and writes the files."""
    from pathlib import Path
    from .design_system import refine
    from .design_system.publication import SiteBusyError
    root = Path(__file__).resolve().parents[1]
    roots = {"output_root": root / "design-system/original", "cache_dir": root / ".cache/design-system"}
    parser = argparse.ArgumentParser(prog="design-system", description="Camada opcional de LLM sobre um design system gerado.")
    sub = parser.add_subparsers(dest="command", required=True)
    export = sub.add_parser("llm-export", help="Gera o pedido que o seu agente vai ler.")
    export.add_argument("site")
    export.add_argument("--kinds", default=",".join(refine.KINDS), help="names,curation,critique,components")
    export.add_argument("--no-screenshots", action="store_true")
    apply = sub.add_parser("llm-apply", help="Valida e aplica a resposta JSON do agente.")
    apply.add_argument("site")
    apply.add_argument("response")
    toggle = sub.add_parser("llm-toggle", help="Liga ou desliga um tipo de sugestão.")
    toggle.add_argument("site")
    toggle.add_argument("--kind", required=True, choices=refine.KINDS)
    group = toggle.add_mutually_exclusive_group(required=True)
    group.add_argument("--on", action="store_true")
    group.add_argument("--off", action="store_true")
    remove = sub.add_parser("llm-remove", help="Remove a camada e volta ao catálogo determinístico.")
    remove.add_argument("site")
    args = parser.parse_args(argv)
    try:
        if args.command == "llm-export":
            kinds = tuple(k.strip() for k in args.kinds.split(",") if k.strip())
            folder = refine.export_request(args.site, kinds=kinds, screenshots=not args.no_screenshots, **roots)
            print("Pedido: " + str(folder / "request.json"))
            print("Tipos: " + ", ".join(kinds))
            print("AVISO: " + refine.WARNING)
        elif args.command == "llm-apply":
            response = json.loads(Path(args.response).read_text(encoding="utf-8"))
            result = refine.apply_response(args.site, response, **roots)
            print("Resultado: " + result.status)
            print("Aceitos: " + (", ".join(result.accepted) or "nenhum"))
            for item in result.rejected:
                print("Recusado: %s (%s): %s" % (item["id"], item.get("kind", ""), item["reason"]))
            return 0 if result.status == "applied" else 1
        elif args.command == "llm-toggle":
            refine.set_enabled(args.site, args.kind, args.on, **roots)
            print("%s: %s" % (args.kind, "ligado" if args.on else "desligado"))
        else:
            refine.remove_layer(args.site, **roots)
            print("Camada removida; o catálogo voltou ao determinístico.")
        return 0
    except (FileNotFoundError, ValueError, OSError) as error:
        print("Falha: " + str(error), file=sys.stderr)
        return 1
    except SiteBusyError as error:
        print("Site ocupado: " + str(error), file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
