
"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull dos prompts do Hub
3. Salva localmente em prompts/bug_to_user_story_v1.yml

SIMPLIFICADO: Usa serialização nativa do LangChain para extrair prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from utils import save_yaml, check_env_vars, print_section_header

load_dotenv()


def pull_prompts_from_langsmith():
    """
    Faz o pull do prompt do LangSmith Hub e salva nesse projeto.
    O retorno será TRUE em caso de sucesso ou FALSE em caso de erro.
    """
    required_vars = ["LANGSMITH_API_KEY"]
    if not check_env_vars(required_vars):
        return False
    
    prompt_name = "leonanluppi/bug_to_user_story_v1"
    output_path = Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v1.yml"

    print(f"Puxando prompt do LangSmith Hub: {prompt_name}")

    try:
        prompt = hub.pull(prompt_name)
    except Exception as e:
        print(f"Erro ao puxar prompt do LangSmith Hub: {e}")
        return False
    
    # Extrai as mensagens do ChatPromptTemplate
    system_prompt = ""
    user_prompt = ""
    for message in prompt.messages:
        role = message.__class__.__name__.lower()
        content = message.prompt.template if hasattr(message, "prompt") else str(message)
        if "system" in role:
            system_prompt = content
        elif "human" in role:
            user_prompt = content
    prompt_data = {
        "bug_to_user_story_v1": {
            "description": "Prompt para converter relatos de bugs em User Stories",
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "version": "v1",
            "tags": ["bug-analysis", "user-story", "product-management"],
        }
    }
    success = save_yaml(prompt_data, str(output_path))
    if success:
        print(f" Prompt salvo em: {output_path}")
    return success

def main():
    """Função principal"""
    print_section_header("Pull do Prompt do LangSmith Hub")
    success = pull_prompts_from_langsmith()
    if success:
        print("\n Pull concluído com sucesso!")
        return 0
    else:
        print("\n Falha ao fazer pull dos prompts.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
