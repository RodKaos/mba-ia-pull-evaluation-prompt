"""
Testes automatizados para validação de prompts.
"""
import pytest
import yaml
import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils import validate_prompt_structure

def load_prompts(file_path: str):
    """Carrega prompts do arquivo YAML."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

class TestPrompts:
    def test_prompt_has_system_prompt(self):
        """Verifica se o campo 'system_prompt' existe e não está vazio."""
        prompts = load_prompts(str(Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"))
        assert prompts is not None
        data = prompts.get("bug_to_user_story_v2", {})
        system = data.get("system_prompt", "")
        assert isinstance(system, str) and system.strip() != ""

    def test_prompt_has_role_definition(self):
        """Verifica se o prompt define uma persona (ex: "Você é um Product Manager")."""
        prompts = load_prompts(str(Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"))
        data = prompts.get("bug_to_user_story_v2", {})
        system = data.get("system_prompt", "") + " " + data.get("description", "")
        # checar por indicações de persona
        assert any(token in system.lower() for token in ["você é", "product manager", "product manager", "como um", "persona"])

    def test_prompt_mentions_format(self):
        """Verifica se o prompt exige formato Markdown ou User Story padrão."""
        prompts = load_prompts(str(Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"))
        data = prompts.get("bug_to_user_story_v2", {})
        combined = (data.get("system_prompt", "") + " " + data.get("user_prompt", "")).lower()
        assert ("como um" in combined) or ("user story" in combined) or ("markdown" in combined)

    def test_prompt_has_few_shot_examples(self):
        """Verifica se o prompt contém exemplos de entrada/saída (técnica Few-shot)."""
        prompts = load_prompts(str(Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"))
        data = prompts.get("bug_to_user_story_v2", {})
        examples = data.get("examples", [])
        assert isinstance(examples, list) and len(examples) >= 2
        for ex in examples:
            assert "input" in ex and "output" in ex

    def test_prompt_no_todos(self):
        """Garante que você não esqueceu nenhum `[TODO]` no texto."""
        prompts = load_prompts(str(Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"))
        s = str(prompts)
        assert "[TODO]" not in s and "TODO" not in s

    def test_minimum_techniques(self):
        """Verifica (através dos metadados do yaml) se pelo menos 2 técnicas foram listadas."""
        prompts = load_prompts(str(Path(__file__).parent.parent / "prompts" / "bug_to_user_story_v2.yml"))
        data = prompts.get("bug_to_user_story_v2", {})
        techniques = data.get("techniques_applied", [])
        assert isinstance(techniques, list) and len(techniques) >= 2

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])