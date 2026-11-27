"""Executa a demonstração com um Ollama real, uma interação por vez."""
import argparse
import json
import time
from pathlib import Path

from AIConfig import OLLAMA_MODEL
from memory import AI_Memory, BASE_DIR

INTERACOES = [
    ("Pedro", "Eu gosto de toranja."),
    ("Pedro", "Eu não gosto mais de toranja."),
    ("Maria", "Meu apelido é Mari."),
    ("Maria", "Minha linguagem favorita é Python."),
    ("Maria", "Ontem participei de um hackathon."),
    ("Maria", "Hoje apresentei meu primeiro projeto."),
    ("Maria", "Bom dia!"),
    ("Maria", "Esqueça meu apelido."),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=OLLAMA_MODEL)
    parser.add_argument("--dir", type=Path, default=BASE_DIR, help="Pasta de dados")
    parser.add_argument("--auto", action="store_true", help="Sem pausas entre falas")
    args = parser.parse_args()
    pasta = args.dir.resolve()
    print(f"Clean BOT | modelo: {args.model}\nMemórias: {pasta}")
    if pasta.exists() and any(pasta.iterdir()):
        print("Aviso: existem dados nessa pasta. Para comparar modelos, use uma pasta nova.")
    mem = AI_Memory(model=args.model, base_dir=pasta)
    falhas = 0
    for i, (usuario, fala) in enumerate(INTERACOES, 1):
        print(f"\n[{i}/{len(INTERACOES)}] {usuario}: {fala}", flush=True)
        inicio = time.perf_counter()
        try:
            resultado = mem.gerenciar_memoria(fala, usuario)
            print(json.dumps(resultado, indent=4, ensure_ascii=False))
        except Exception as e:
            falhas += 1
            print(f"ERRO: {e}")
        print(f"Tempo: {time.perf_counter() - inicio:.2f} s")
        if not args.auto:
            input("Inspecione os arquivos e pressione ENTER para continuar...")

    # Nova instância: prova que os dados não dependem do objeto anterior.
    mem = AI_Memory(model=args.model, base_dir=pasta)
    print("\n--- Contexto recuperado da Maria ---")
    print(mem.montar_contexto("Maria", "Qual minha linguagem favorita?"))
    print(f"\nFalhas: {falhas}/{len(INTERACOES)}")
    return 1 if falhas else 0


if __name__ == "__main__":
    raise SystemExit(main())
