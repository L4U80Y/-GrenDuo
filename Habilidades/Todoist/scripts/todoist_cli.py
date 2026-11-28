#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Todoist CLI Helper para OpenClaw (REST API v2)
Projetado para execução por agentes autônomos (Andrea & Nycia).
Zero dependências externas (utiliza urllib.request nativo).
"""

import sys
import os
import json
import argparse
import urllib.request
import urllib.error
import urllib.parse

API_BASE_URL = "https://api.todoist.com/rest/v2"


def get_api_token() -> str:
    token = os.environ.get("TODOIST_API_TOKEN", "").strip()
    if not token:
        # Tenta ler de arquivo .env local se existir
        env_paths = [
            os.path.join(os.path.dirname(__file__), "..", ".env"),
            os.path.join(os.getcwd(), ".env"),
        ]
        for p in env_paths:
            if os.path.isfile(p):
                with open(p, "r", encoding="utf-8") as f:
                    for line in f:
                        if line.startswith("TODOIST_API_TOKEN="):
                            token = line.split("=", 1)[1].strip().strip('"').strip("'")
                            break
            if token:
                break

    if not token:
        print(json.dumps({
            "status": "error",
            "message": "TODOIST_API_TOKEN não encontrado. Configure a variável de ambiente TODOIST_API_TOKEN ou crie um arquivo .env."
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    return token


def make_request(method: str, endpoint: str, payload: dict = None, params: dict = None) -> dict:
    token = get_api_token()
    url = f"{API_BASE_URL}{endpoint}"
    if params:
        query_string = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
        url = f"{url}?{query_string}"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "OpenClaw-Todoist-Skill/1.0"
    }

    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status_code = resp.getcode()
            if status_code == 204:
                return {"status": "success", "http_code": 204, "message": "Operação realizada com sucesso"}
            body = resp.read().decode("utf-8")
            if body:
                return json.loads(body)
            return {"status": "success", "http_code": status_code}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8") if e.fp else ""
        try:
            err_json = json.loads(err_body)
        except Exception:
            err_json = err_body
        return {
            "status": "error",
            "http_code": e.code,
            "error_message": str(e),
            "details": err_json
        }
    except urllib.error.URLError as e:
        return {
            "status": "error",
            "error_message": f"Erro de conexão com a API do Todoist: {e.reason}"
        }


def cmd_test(args):
    """Testa a conectividade e a validade do Token de API"""
    res = make_request("GET", "/projects")
    if isinstance(res, list):
        print(json.dumps({
            "status": "success",
            "connected": True,
            "total_projects": len(res),
            "message": "Conexão com Todoist validada com sucesso!"
        }, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_list_tasks(args):
    params = {}
    if args.filter:
        params["filter"] = args.filter
    if args.project_id:
        params["project_id"] = args.project_id
    if args.section_id:
        params["section_id"] = args.section_id

    tasks = make_request("GET", "/tasks", params=params)
    if isinstance(tasks, list):
        simplified = []
        for t in tasks:
            due = t.get("due", {})
            simplified.append({
                "id": t.get("id"),
                "content": t.get("content"),
                "description": t.get("description"),
                "priority": t.get("priority"),
                "due": due.get("string") or due.get("date") if due else None,
                "is_completed": t.get("is_completed", False),
                "url": t.get("url")
            })
        print(json.dumps({
            "status": "success",
            "count": len(simplified),
            "tasks": simplified
        }, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(tasks, ensure_ascii=False, indent=2))


def cmd_add_task(args):
    payload = {"content": args.content}
    if args.description:
        payload["description"] = args.description
    if args.due_string:
        payload["due_string"] = args.due_string
    if args.priority:
        payload["priority"] = int(args.priority)
    if args.project_id:
        payload["project_id"] = args.project_id
    if args.section_id:
        payload["section_id"] = args.section_id

    res = make_request("POST", "/tasks", payload=payload)
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_close_task(args):
    res = make_request("POST", f"/tasks/{args.task_id}/close")
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_reopen_task(args):
    res = make_request("POST", f"/tasks/{args.task_id}/reopen")
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_delete_task(args):
    res = make_request("DELETE", f"/tasks/{args.task_id}")
    print(json.dumps(res, ensure_ascii=False, indent=2))


def cmd_list_projects(args):
    projects = make_request("GET", "/projects")
    if isinstance(projects, list):
        simplified = [
            {"id": p.get("id"), "name": p.get("name"), "is_inbox": p.get("is_inbox_project", False)}
            for p in projects
        ]
        print(json.dumps({
            "status": "success",
            "count": len(simplified),
            "projects": simplified
        }, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(projects, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Todoist CLI Helper para Agentes OpenClaw")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # test
    sub_test = subparsers.add_parser("test", help="Testa conectividade com Todoist")
    sub_test.set_defaults(func=cmd_test)

    # list-tasks
    sub_list = subparsers.add_parser("list-tasks", help="Lista tarefas ativas")
    sub_list.add_argument("--filter", "-f", help="Filtro Todoist (ex: today, overdue, 7 days)")
    sub_list.add_argument("--project-id", "-p", help="Filtrar por ID do Projeto")
    sub_list.add_argument("--section-id", "-s", help="Filtrar por ID da Seção")
    sub_list.set_defaults(func=cmd_list_tasks)

    # add-task
    sub_add = subparsers.add_parser("add-task", help="Cria nova tarefa")
    sub_add.add_argument("--content", "-c", required=True, help="Título da tarefa")
    sub_add.add_argument("--description", "-d", help="Descrição detalhada")
    sub_add.add_argument("--due-string", help="Data de vencimento em texto (ex: 'today at 15:00', 'tomorrow')")
    sub_add.add_argument("--priority", choices=["1", "2", "3", "4"], default="1", help="Prioridade (1=Normal, 4=Urgente)")
    sub_add.add_argument("--project-id", help="ID do Projeto de destino")
    sub_add.add_argument("--section-id", help="ID da Seção de destino")
    sub_add.set_defaults(func=cmd_add_task)

    # close-task
    sub_close = subparsers.add_parser("close-task", help="Conclui uma tarefa")
    sub_close.add_argument("task_id", help="ID da tarefa")
    sub_close.set_defaults(func=cmd_close_task)

    # reopen-task
    sub_reopen = subparsers.add_parser("reopen-task", help="Reabre uma tarefa concluída")
    sub_reopen.add_argument("task_id", help="ID da tarefa")
    sub_reopen.set_defaults(func=cmd_reopen_task)

    # delete-task
    sub_delete = subparsers.add_parser("delete-task", help="Remove uma tarefa")
    sub_delete.add_argument("task_id", help="ID da tarefa")
    sub_delete.set_defaults(func=cmd_delete_task)

    # list-projects
    sub_proj = subparsers.add_parser("list-projects", help="Lista os projetos disponíveis")
    sub_proj.set_defaults(func=cmd_list_projects)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
