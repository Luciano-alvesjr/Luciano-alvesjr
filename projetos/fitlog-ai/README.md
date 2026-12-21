# FitLog AI

**Em planejamento · Especificação técnica v0.1**

Assistente de registro alimentar e de treino por voz no WhatsApp. A primeira entrega prevista é receber um áudio em português e devolver a transcrição na mesma conversa. Este documento descreve o comportamento proposto. Ainda não há aplicação executável nesta pasta.

## Fluxo de referência

> Hoje pesei 80 quilos. No almoço comi 150 gramas de arroz cozido e uma concha de feijão. Corrige o supino de ontem de 70 para 75 quilos.

| Intenção | Dados extraídos | Regra |
| --- | --- | --- |
| Registrar pesagem | 80 kg, hoje | Resolver a data no fuso do usuário |
| Registrar refeição | Arroz cozido, 150 g e feijão, 1 concha | Usar a porção personalizada ou identificar a estimativa |
| Corrigir treino | Supino, ontem, 70 → 75 kg | Pedir a série se houver mais de uma correspondência |

A resposta deve distinguir ações salvas de ações pendentes. Voz, texto e botões devem permitir consultar, corrigir, excluir e desfazer registros. Uma resposta curta como “a segunda” deve resolver a pendência sem repetir o almoço.

## Arquitetura proposta

Monólito modular em Java 21 e Spring Boot com PostgreSQL. O piloto local prevê dois usuários autorizados e prioriza serviços sem custo de API.

```mermaid
flowchart TD
  WA["WhatsApp Cloud API"] -->|POST /webhook| W["Validação e deduplicação"]
  W -->|Áudio| T["Transcrição em português"]
  T --> P["Extração de intenções e contexto"]
  W -->|Texto ou botão| P
  P --> D["Validação das ações por usuário"]
  D --> N["Nutrição"]
  D --> E["Treino e pesagens"]
  N --> B[("PostgreSQL")]
  E --> B
  B --> R["Resumo e painéis em PNG"]
  R --> WA
```

- **Entrada HTTP** — Usar GET /webhook para verificação e POST /webhook para eventos. Validar a assinatura, persistir o identificador único da mensagem e processar áudio fora da requisição.
- **Voz** — Avaliar Whisper local com áudios reais em português. Medir latência e erros em quantidades, unidades e nomes de exercícios antes de escolher o modelo.
- **Nutrição** — Manter alimento, preparo, fonte e nutrientes por 100 g. Calcular cada nutriente em Java com `valor_por_100g × massa_em_g / 100`. Salvar a conversão usada para preservar o histórico quando uma porção mudar.
- **Treino** — Registrar sessão, exercício, série, carga, repetições e RIR opcional. Comparar séries em condições semelhantes.
- **Privacidade** — Restringir consultas e alterações ao remetente autorizado. Descartar áudio após processamento, manter credenciais fora do repositório e usar exemplos sintéticos nos testes.

## Painéis na conversa

O painel diário combina um círculo de progresso calórico com barras de proteínas, carboidratos e gorduras. Exibir valores e metas em números, com fundo verde-floresta e destaques em verde-limão.

O relatório mensal compara médias semanais de peso, ingestão registrada, frequência e desempenho com o mês anterior. Calcular a média semanal a partir das médias diárias disponíveis e informar quantos dias tiveram pesagem. Dias sem registros ficam ausentes. Uma correção retroativa deve atualizar os períodos afetados.

Idade, altura, peso, objetivo e experiência contextualizam as estimativas. Separar observações de hipóteses e sinalizar dados insuficientes. A variação de peso isolada não determina ganho muscular nem mede o metabolismo.

## Critérios de aceite do piloto

- [ ] Devolver a transcrição de um áudio no mesmo chat.
- [ ] Extrair múltiplas ações do exemplo e confirmar apenas os dados ambíguos.
- [ ] Reprocessar o mesmo evento sem duplicar registros.
- [ ] Corrigir uma porção por voz e conferir os novos totais após desfazer.
- [ ] Impedir que um usuário consulte ou altere registros do outro.
- [ ] Gerar o painel diário e o comparativo mensal com semanas incompletas.
