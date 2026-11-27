# Clean BOT — Memory Demo

Esqueleto didático independente do Clean BOT Lab. Python + Ollama + Pydantic + arquivos locais. Não é um chatbot completo: demonstra apenas a extração, validação, escrita e recuperação de memórias, sem embeddings e sem frameworks de agentes.

## Executar no CachyOS (Python 3.10+)

Dentro da pasta extraída:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
ollama list
```

O servidor Ollama precisa estar disponível (por padrão, `http://localhost:11434`). Se não estiver, inicie o serviço já instalado, ou execute `ollama serve` em outro terminal. Não execute duas instâncias na mesma porta.

Modelo inicial sugerido: `qwen3.5:4b`. Se ainda não estiver instalado:

```bash
ollama pull qwen3.5:4b
```

Para executar a demonstração:

```bash
python main.py
```

Abra a pasta do projeto no seu editor (ex.: VS Code). O programa pausa depois de cada interação; abra `memory/users/` e `memory/episodes/` para acompanhar os arquivos que forem criados. Nenhum dado fictício é pré-carregado. As operações exibidas são produzidas pelo modelo real; o comportamento pode variar.

## Arquivos

- `AIConfig.py`: modelo padrão.
- `memory.py`: SemanticMemory, EpisodicMemory, esquema Pydantic, prompt e AI_Memory (orquestrador).
- `main.py`: oito interações, tempo de cada chamada e leitura final por uma nova instância.
- `test_memory.py`: testes automatizados com respostas controladas, sem inferência real.
- `requirements.txt`: duas dependências diretas.

Após rodar, se o modelo seguir as instruções, a estrutura será:

```text
memory/
├── users/
│   ├── pedro.json
│   └── maria.json
└── episodes/
    └── maria.jsonl
```

O JSON guarda o estado atual de fatos, com data de atualização. O JSONL guarda um objeto por linha, com o momento do registro (não necessariamente a data do evento). Exemplo esperado, não resultado real:

```json
{
    "preferencia_banana": {
        "value": "Não gosta de banana",
        "updated_at": "<data e hora da gravação>"
    }
}
```

## Comparar modelos

```bash
python main.py --model qwen3.5:4b --dir memory-qwen4b --auto
python main.py --model qwen3.5:9b --dir memory-qwen9b --auto
```

Use modelos que constem em `ollama list`. Use uma pasta nova a cada rodada para uma comparação justa; o programa nunca apaga memórias automaticamente. `--auto` desativa as pausas. O padrão é `memory/` dentro do projeto; caminhos fornecidos em `--dir` são relativos ao diretório de execução.

Critérios: JSON válido, mesma chave ao mudar opinião, separação entre fatos e episódios, não registrar cumprimentos, remover apelido, não inventar fatos, tempo adequado. Compare também os arquivos gerados. `temperature=0` reduz variação mas não garante resultados idênticos. A primeira chamada pode incluir carregamento do modelo. O modelo maior é apenas um candidato a testar, não uma garantia de qualidade.

## Roteiro da demonstração

1. Pedro gosta de banana: espera-se uma chave nova.
2. Pedro deixa de gostar: espera-se atualização da mesma chave, não exclusão.
3. Maria tem apelido: espera-se um arquivo separado.
4. Maria prefere Python: espera-se um segundo fato.
5. Maria participou de um hackathon: espera-se um episódio.
6. Maria apresentou um projeto: espera-se outra linha no JSONL.
7. Bom dia: espera-se nenhuma gravação.
8. Esqueça o apelido: espera-se remoção do fato.

No final, uma nova instância lê as memórias e monta o contexto de Maria. Não envia esse contexto para uma chamada de geração de resposta: o foco é mostrar o subsistema de memória.

## Testes

```bash
python -m unittest -v
```

Os testes validam o Python com respostas controladas. Não verificam se o seu modelo classifica fatos corretamente. Não houve inferência real no ambiente em que o projeto foi preparado.

## Limites intencionais

- O Pydantic valida o formato, não a veracidade das informações. O extrator pode errar ou criar chaves duplicadas.
- Para poucos fatos, recupera todos; para mais de dez, ordena por palavras em comum. Não é busca semântica por embeddings.
- IDs derivados do nome podem colidir; não há autenticação. Use usuários fictícios, um único processo, e poucos registros.
- O `remove` afeta fatos semânticos, não apaga episódios anteriores nem garante eliminação integral de dados pessoais. Não é um sistema de privacidade pronto para produção.
- JSON e JSONL não têm transação conjunta; uma falha de escrita pode deixar apenas parte das mudanças gravadas. Arquivos malformados geram erro em vez de serem sobrescritos.
- O `think=False` solicita que não haja thinking; o comportamento depende do modelo e da versão do Ollama. Caso necessário, retire essa opção ou atualize o cliente/servidor. `num_ctx` e `num_predict` são limites para esta pequena demo.

## Fontes

- https://docs.ollama.com/capabilities/structured-outputs
- https://docs.ollama.com/capabilities/thinking
- https://ollama.com/library/qwen3.5
