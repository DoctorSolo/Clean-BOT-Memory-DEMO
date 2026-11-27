"""Testes locais com respostas controladas (não medem a qualidade do Ollama)."""
import json
import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError
from memory import AI_Memory


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.output = {"operations": [], "episode": None}
        self.mem = AI_Memory(base_dir=self.root, chat=self.fake_chat)

    def fake_chat(self, **kwargs):
        self.request = kwargs
        return {"message": {"content": json.dumps(self.output)}}

    def send(self, user, operations=None, episode=None, fala="Fala de teste"):
        self.output = {"operations": operations or [], "episode": episode}
        return self.mem.gerenciar_memoria(fala, user)

    def test_criar_e_atualizar(self):
        for value in ["Gosta de banana", "Não gosta de banana"]:
            self.send("Pedro", [{"op": "set", "key": "preferencia_banana", "value": value}])
        fatos = self.mem.semantic.load("pedro")
        self.assertEqual(len(fatos), 1)
        self.assertEqual(fatos["preferencia_banana"]["value"], "Não gosta de banana")
        self.assertIn("Gosta de banana", self.request["messages"][1]["content"])
        self.assertFalse(self.request["think"])
        self.assertIsInstance(self.request["format"], dict)

    def test_isolamento_e_persistencia(self):
        self.send("Maria", [{"op": "set", "key": "apelido", "value": "Mari"}])
        outra = AI_Memory(base_dir=self.root, chat=self.fake_chat)
        self.assertEqual(outra.semantic.load("pedro"), {})
        self.assertIn("Mari", outra.montar_contexto("Maria", "Meu apelido?"))

    def test_remover(self):
        self.send("Maria", [{"op": "set", "key": "apelido", "value": "Mari"}])
        self.send("Maria", [{"op": "remove", "key": "apelido"}])
        self.assertEqual(self.mem.semantic.load("maria"), {})

    def test_episodios(self):
        self.send("Maria", episode="Participou de um hackathon.")
        self.send("Maria", episode="Apresentou um projeto.")
        self.assertEqual(len(self.mem.episodic.recent("maria")), 2)
        self.assertIn("hackathon", self.mem.montar_contexto("Maria", "O que fiz?"))
        self.assertEqual(self.mem.semantic.load("maria"), {})

    def test_sem_operacoes(self):
        self.send("Maria")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_rejeita_set_invalido(self):
        with self.assertRaises(ValidationError):
            self.send("Maria", [{"op": "set", "key": "apelido"}], "Não deve gravar")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_recuperacao_lexical(self):
        ops = [{"op": "set", "key": f"fato_{i}", "value": str(i)} for i in range(12)]
        ops.append({"op": "set", "key": "linguagem_favorita", "value": "Python"})
        self.send("Maria", ops)
        resultado = self.mem.semantic.retrieve("maria", "Qual minha linguagem favorita?", top_k=1)
        self.assertEqual(list(resultado), ["linguagem_favorita"])

    def test_json_corrompido_preservado(self):
        path = self.root / "users" / "maria.json"
        path.parent.mkdir()
        path.write_text("{arquivo inválido", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            self.send("Maria")
        self.assertEqual(path.read_text(encoding="utf-8"), "{arquivo inválido")


if __name__ == "__main__":
    unittest.main()
