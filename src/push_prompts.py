"""
Script para fazer push de prompts otimizados ao LangSmith Prompt Hub.

Este script:
1. Lê os prompts otimizados de prompts/bug_to_user_story_v2.yml
2. Valida os prompts
3. Faz push PÚBLICO para o LangSmith Hub (system + user template)
4. Adiciona metadados (tags, descrição, técnicas utilizadas)
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from langchain_core.prompts import (
    AIMessagePromptTemplate,
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
)
from utils import load_yaml, check_env_vars, print_section_header

load_dotenv()


def validate_prompt(prompt_data: dict) -> tuple[bool, list]:
    """Valida estrutura básica de um prompt."""
    errors = []

    for field in ["description", "system_prompt", "version"]:
        if field not in prompt_data:
            errors.append(f"Campo obrigatório faltando: '{field}'")

    system_prompt = prompt_data.get("system_prompt", "").strip()
    if not system_prompt:
        errors.append("system_prompt está vazio")

    for marker in ["[TODO]", "[PREENCHER]", "[FIXME]"]:
        if marker in system_prompt:
            errors.append(f"system_prompt contém marcador pendente: {marker}")

    techniques = prompt_data.get("techniques_applied", [])
    if len(techniques) < 2:
        errors.append(f"Mínimo de 2 técnicas requeridas, encontradas: {len(techniques)}")

    return (len(errors) == 0, errors)


def push_prompt_to_langsmith(prompt_name: str, prompt_data: dict) -> bool:
    """Faz push do prompt para o LangSmith Hub (PÚBLICO)."""
    system_prompt = prompt_data.get("system_prompt", "")
    user_prompt = prompt_data.get("user_prompt", "{bug_report}")
    description = prompt_data.get("description", "")
    tags = prompt_data.get("tags", [])
    techniques = prompt_data.get("techniques_applied", [])
    few_shot_examples = prompt_data.get("few_shot_examples", []) or []

    full_description = description
    if techniques:
        full_description += f"\n\nTécnicas aplicadas: {', '.join(techniques)}"

    messages = [SystemMessagePromptTemplate.from_template(system_prompt)]
    for pair in few_shot_examples:
        human_txt = pair.get("human", "")
        ai_txt = pair.get("ai", "")
        if not human_txt or not ai_txt:
            continue
        messages.append(HumanMessagePromptTemplate.from_template(human_txt))
        messages.append(AIMessagePromptTemplate.from_template(ai_txt))
    messages.append(HumanMessagePromptTemplate.from_template(user_prompt))

    prompt_template = ChatPromptTemplate.from_messages(messages)

    if few_shot_examples:
        print(f"  ✓ Few-shot multi-turn: {len(few_shot_examples)} pares Human/AI adicionados")

    try:
        print(f"  Fazendo push para: {prompt_name}")
        hub.push(
            prompt_name,
            prompt_template,
            new_repo_is_public=True,
            new_repo_description=full_description,
            tags=tags if tags else None,
        )
        print(f"  ✓ Push concluído: https://smith.langchain.com/hub/{prompt_name}")
        return True
    except Exception as e:
        error_msg = str(e)
        if "Nothing to commit" in error_msg or "409" in error_msg:
            print("  ⚠ 409: Conteúdo idêntico ao último commit no LangSmith.")
            print("  → Modifique o YAML antes de fazer push novamente.")
        else:
            print(f"  ✗ Erro ao fazer push: {e}")
        return False


def main() -> int:
    print_section_header("Push de Prompts Otimizados para o LangSmith Hub")

    if not check_env_vars(["LANGSMITH_API_KEY", "USERNAME_LANGSMITH_HUB"]):
        return 1

    username = os.getenv("USERNAME_LANGSMITH_HUB")
    yaml_path = Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"

    print(f"Carregando prompts de: {yaml_path}\n")
    all_prompts = load_yaml(str(yaml_path))
    if not all_prompts:
        print("Não foi possível carregar o arquivo de prompts.")
        return 1

    success_count = fail_count = 0

    for key, prompt_data in all_prompts.items():
        # Publicar somente prompts *_v2
        if not str(key).lower().endswith("_v2"):
            print(f"Processando: {key}")
            print(f"  Pulando publicação: somente versões '*_v2' serão publicadas.")
            continue

        prompt_hub_name = f"{username}/{key}"
        print(f"Processando: {key}")

        is_valid, errors = validate_prompt(prompt_data)
        if not is_valid:
            print("  ✗ Prompt inválido:")
            for err in errors:
                print(f"     - {err}")
            fail_count += 1
            continue

        if push_prompt_to_langsmith(prompt_hub_name, prompt_data):
            success_count += 1
        else:
            fail_count += 1

    print_section_header("Resumo do Push")
    print(f"Sucessos: {success_count}")
    print(f"Falhas:   {fail_count}")

    if fail_count > 0:
        print("\n  Alguns prompts não foram publicados. Verifique os erros acima.")
        return 1

    print("\n  Todos os prompts publicados com sucesso!")
    return 0


if __name__ == "__main__":
    sys.exit(main())