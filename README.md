# Assembler — Montador Hack

Montador desenvolvido para a disciplina de Compiladores, com o objetivo de traduzir programas escritos em Assembly Hack (`.asm`) para código de máquina binário (`.hack`), compatível com a arquitetura Hack e com o CPU Emulator do Nand2Tetris.

## Integrantes

| Integrante | Matrícula |
| --- | --- |
| Gabriel André Barreto Olimpio dos Santos | 20260001301 |
| Hellen Neves Barbosa | 20260001348 |

## Linguagem e requisitos

- Linguagem: Python 3.
- Versão utilizada na validação: Python 3.14.4.
- Dependências: apenas a biblioteca padrão do Python.
- Ambiente de validação: Linux (Ubuntu).

## Arquitetura do projeto

O código foi dividido em módulos com responsabilidades distintas, seguindo a estrutura proposta para o montador Hack.

```text
assembler/
├── hack_assembler/
│   └── code/
│       └── code.py
├── main/
│   └── main.py
├── parser/
│   └── parser.py
├── symbol_table/
│   └── symbol_table.py
├── tests/
│   ├── test_code.py
│   └── test_parser.py
├── .gitignore
├── assembler
└── README.md
```

| Componente | Responsabilidade |
| --- | --- |
| `Parser` | Lê o arquivo Assembly, remove espaços em branco e comentários, classifica as instruções e extrai os campos `symbol`, `dest`, `comp` e `jump`. |
| `Code` | Converte os mnemônicos `comp`, `dest` e `jump` em seus respectivos campos binários, incluindo os aliases `DM` e `ADM`. |
| `SymbolTable` | Armazena e consulta símbolos predefinidos, rótulos e variáveis. |
| `Main` | Coordena as duas passagens, resolve os símbolos, codifica as instruções e gera o arquivo `.hack`. |
| `assembler` | Ponto de entrada para a execução pela linha de comando. |
| `tests` | Contém os testes unitários dos módulos Code e Parser. |

## Etapas de implementação

### Etapa 1 — Programas sem símbolos

A primeira etapa realiza a tradução de instruções A com valores numéricos e instruções C. A versão correspondente está identificada pela tag `etapa1` no histórico do repositório.

- Instrução A: `0vvvvvvvvvvvvvvv`, com valores entre 0 e 32767.
- Instrução C: `111accccccdddjjj`, composta pelos campos `comp`, `dest` e `jump`.

Exemplo de codificação de uma instrução C:

```text
MD=M+1

Prefixo    Comp      Dest   Jump
111        1110111   011    000

Resultado: 1111110111011000
```

### Etapa 2 — Programas com símbolos

A implementação completa utiliza um algoritmo de duas passagens:

1. **Primeira passagem:** percorre as instruções e registra os rótulos na tabela de símbolos com o endereço da próxima instrução na ROM. As declarações de rótulos não incrementam o endereço da ROM e não geram código binário.
2. **Segunda passagem:** reinicia o Parser, resolve os operandos das instruções A e gera o código binário das instruções A e C. Variáveis ainda não cadastradas recebem endereços consecutivos a partir de RAM[16].

A tabela é inicializada com os seguintes símbolos predefinidos:

| Símbolo | Endereço |
| --- | ---: |
| `R0` a `R15` | 0 a 15 |
| `SP` | 0 |
| `LCL` | 1 |
| `ARG` | 2 |
| `THIS` | 3 |
| `THAT` | 4 |
| `SCREEN` | 16384 |
| `KBD` | 24576 |

As duas passagens permitem resolver rótulos utilizados antes de sua declaração e reutilizar o endereço de uma variável já cadastrada.

O montador também verifica o limite de endereçamento das instruções A, a capacidade da ROM, a validade dos nomes dos símbolos e a ocorrência de rótulos duplicados, além de tratar erros de leitura e mnemônicos desconhecidos.

## Build e execução

Por se tratar de um projeto em Python, não é necessária uma etapa de compilação nem a instalação de bibliotecas externas.

Após clonar o repositório, acesse sua pasta raiz e verifique a versão do Python:

```bash
python3 --version
```

Caso necessário, conceda permissão de execução ao arquivo `assembler`:

```bash
chmod +x assembler
```

Execute o montador informando o caminho do arquivo `.asm`:

```bash
./assembler caminho/Programa.asm
```

O arquivo `Programa.hack` será gerado no mesmo diretório do arquivo de entrada, com uma instrução de 16 bits por linha. Comentários, linhas vazias e declarações de rótulos não geram instruções no arquivo de saída.

Alternativamente, é possível executar o ponto de entrada diretamente pelo Python:

```bash
python3 assembler caminho/Programa.asm
```

### Exemplo de uso

Entrada (`Add.asm`):

```asm
@2
D=A
@3
D=D+A
@0
M=D
```

Execução (considerando os materiais de teste organizados localmente em `projects/06/`):

```bash
./assembler projects/06/add/Add.asm
```

Saída (`Add.hack`):

```text
0000000000000010
1110110000010000
0000000000000011
1110000010010000
0000000000000000
1110001100001000
```

Ao executar o binário no CPU Emulator, o programa armazena o resultado da operação `2 + 3` em `RAM[0]`.

## Testes unitários

Os testes foram implementados com o módulo `unittest` da biblioteca padrão do Python.

Para executá-los a partir da raiz do repositório:

```bash
python3 -m unittest discover -s tests -v
```

| Módulo | Testes executados | Aprovados |
| --- | ---: | ---: |
| Code | 4 | 4 |
| Parser | 3 | 3 |
| **Total** | **7** | **7** |

## Validação funcional — Project 06

Os programas de teste foram obtidos nos [materiais disponibilizados pelo professor](https://drive.google.com/drive/folders/1XPgeFlYWe6-FgIAc6EMT4ur-p5XDk4-0?usp=drive_link). Para reproduzir os testes com os comandos abaixo, organize os arquivos localmente em `projects/06/`, com as subpastas `add`, `max`, `rect` e `pong`.

### Resultados da tradução

Os sete programas foram traduzidos pelo montador completo e comparados com a saída do Assembler oficial do Nand2Tetris Web IDE.

| Etapa | Programa | Instruções geradas | Comparação com Assembler oficial |
| --- | --- | ---: | --- |
| 1 | `Add.asm` | 6 | Aprovado |
| 1 | `MaxL.asm` | 16 | Aprovado |
| 1 | `RectL.asm` | 25 | Aprovado |
| 1 | `PongL.asm` | 27483 | Aprovado |
| 2 | `Max.asm` | 16 | Aprovado |
| 2 | `Rect.asm` | 25 | Aprovado |
| 2 | `Pong.asm` | 27483 | Aprovado |
| | **Total** | **55054** | **7/7 aprovados** |

A validação incluiu os programas obrigatórios e os programas recomendados (`PongL` e `Pong`).

### Comparação entre as versões com e sem símbolos

Para verificar a resolução de símbolos, foram comparados os arquivos gerados para cada par de programas utilizando o comando `diff`:

```bash
diff projects/06/max/Max.hack projects/06/max/MaxL.hack
diff projects/06/rect/Rect.hack projects/06/rect/RectL.hack
diff projects/06/pong/Pong.hack projects/06/pong/PongL.hack
```

| Comparação | Resultado |
| --- | --- |
| `Max.hack` × `MaxL.hack` | Idênticos |
| `Rect.hack` × `RectL.hack` | Idênticos |
| `Pong.hack` × `PongL.hack` | Idênticos |

Nenhuma divergência foi identificada nas três comparações.

### Reprodução da comparação com a referência oficial

1. Acesse o [Nand2Tetris Web IDE](https://nand2tetris.github.io/web-ide/) e selecione o Assembler.
2. Carregue o arquivo `.asm` na área **Source** e execute a tradução.
3. Carregue o `.hack` produzido pelo montador deste projeto na área **Compare Code**.
4. Utilize a opção **Compare** para verificar a correspondência dos binários.

### Execução no CPU Emulator

Os arquivos `.hack` produzidos pelo projeto foram carregados e executados no CPU Emulator oficial, obtendo-se os seguintes resultados:

| Programa | Condição de teste | Resultado esperado | Resultado obtido | Situação |
| --- | --- | --- | --- | --- |
| Add | Soma de 2 e 3 | RAM[0] = 5 | RAM[0] = 5 | Aprovado |
| Max | RAM[0] = 8; RAM[1] = 3 | RAM[2] = 8 | RAM[2] = 8 | Aprovado |
| Max | RAM[0] = 3; RAM[1] = 9 | RAM[2] = 9 | RAM[2] = 9 | Aprovado |
| Max | RAM[0] = 7; RAM[1] = 7 | RAM[2] = 7 | RAM[2] = 7 | Aprovado |
| Rect | RAM[0] = 16 | Retângulo de 16 × 16 pixels | Retângulo desenhado na tela | Aprovado |
| Pong | Execução e interação pelo teclado | Jogo funcionando | Jogo executado com sucesso | Aprovado |

As versões sem símbolos de Max, Rect e Pong possuem binários idênticos aos das respectivas versões com símbolos, conforme as comparações anteriores.

## Versionamento

O desenvolvimento foi organizado em commits referentes à implementação dos módulos, à montagem sem símbolos e à resolução de símbolos. A tag `etapa1` identifica o marco de implementação do montador sem símbolos.

Para consultar o histórico e as tags:

```bash
git log --oneline
git tag
```

## 🎥 Vídeo de Apresentação

**Link do vídeo:** [CLIQUE AQUI PARA ASSISTIR](https://drive.google.com/file/d/122xaKKRZUGE_cy42J4muN38IA1lJgBFP/view?usp=sharing)

## Referências

- [Especificações do trabalho — Assembler: Montador Hack](https://profsergiocosta.notion.site/Assembler-Montador-Hack-40fcce97509380fcac7ed3c828152941)
- Nisan, N.; Schocken, S. *The Elements of Computing Systems*. Capítulo 6 — Assembler.
- [Nand2Tetris — Web IDE](https://nand2tetris.github.io/web-ide/)
- [Materiais de teste do Project 06](https://drive.google.com/drive/folders/1XPgeFlYWe6-FgIAc6EMT4ur-p5XDk4-0?usp=drive_link)
