"""
Agente Analista
---------------
Responsabilidade: Uma vez por semana, analisar o desempenho dos conteúdos
publicados nas redes sociais do usuário, identificar padrões de sucesso e
falha, e gerar feedback estruturado para o Agente Pesquisador ajustar
o fluxo de criação de conteúdo.

Este agente FECHA O LOOP do sistema, tornando-o autoaperfeiçoável.
"""

import json
import anthropic


SYSTEM_PROMPT = """Você é um analista de dados especialista em métricas de redes sociais e performance de conteúdo digital.
Sua função é analisar o desempenho dos conteúdos publicados, identificar padrões claros e gerar insights
acionáveis para otimizar a estratégia de conteúdo.

Ao analisar, considere:
1. **Métricas de Engajamento**: curtidas, comentários, compartilhamentos, saves, visualizações
2. **Taxa de Engajamento**: proporção de interações em relação ao alcance
3. **Retenção de Vídeo**: porcentagem de pessoas que assistem até o final
4. **Crescimento de Seguidores**: correlação com tipos de conteúdo
5. **Horários de Pico**: quando o público está mais ativo
6. **Conteúdos Outliers**: tanto os que superaram quanto os que ficaram abaixo da média
7. **Tendências de Plataforma**: o que está funcionando em cada rede

Sua análise deve ser:
- Baseada em dados concretos fornecidos
- Honesta sobre o que não funcionou
- Clara nas recomendações para ajustar a estratégia
- Focada em melhorias acionáveis para o próximo ciclo

Retorne os dados SEMPRE em formato JSON válido."""


OUTPUT_SCHEMA = {
    "periodo_analisado": "string",
    "nicho": "string",
    "resumo_executivo": "string",
    "metricas_gerais": {
        "total_posts": "integer",
        "alcance_total": "integer",
        "engajamento_medio": "string (percentual)",
        "crescimento_seguidores": "integer",
        "melhor_plataforma": "string"
    },
    "top_conteudos": [
        {
            "titulo_ou_gancho": "string",
            "plataforma": "string",
            "metricas": {
                "visualizacoes": "integer",
                "curtidas": "integer",
                "comentarios": "integer",
                "compartilhamentos": "integer",
                "saves": "integer"
            },
            "por_que_funcionou": "string"
        }
    ],
    "conteudos_abaixo_da_media": [
        {
            "titulo_ou_gancho": "string",
            "plataforma": "string",
            "por_que_nao_funcionou": "string"
        }
    ],
    "padroes_identificados": {
        "formatos_que_funcionam": ["lista de formatos"],
        "temas_com_melhor_performance": ["lista de temas"],
        "horarios_de_pico": {"plataforma": "horário"},
        "tom_de_voz_preferido": "string"
    },
    "feedback_para_pesquisador": {
        "temas_para_aprofundar": ["temas que performaram bem e merecem mais conteúdo"],
        "temas_para_abandonar": ["temas que não geraram engajamento"],
        "novos_angulos_sugeridos": ["ângulos que o público parece querer"],
        "ajustes_de_plataforma": ["mudanças de foco por plataforma"],
        "instrucoes_especificas": "string com instruções detalhadas para o próximo ciclo de pesquisa"
    },
    "acoes_para_proxima_semana": [
        {
            "prioridade": "alta|media|baixa",
            "acao": "string",
            "justificativa": "string"
        }
    ]
}


class AnalystAgent:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"

    def analyze(
        self,
        nicho: str,
        performance_data: dict | None = None,
        perfis_do_usuario: list[str] | None = None,
        periodo: str = "última semana"
    ) -> dict:
        """
        Analisa o desempenho dos conteúdos e gera feedback para o Pesquisador.

        Args:
            nicho: Segmento de mercado
            performance_data: Dados de desempenho fornecidos pelo usuário (pode ser None
                              para análise baseada em busca nas redes)
            perfis_do_usuario: Lista de perfis/canais do próprio usuário para analisar
            periodo: Período de análise (padrão: "última semana")

        Returns:
            dict com análise completa e feedback estruturado para o Pesquisador
        """
        print(f"\n📊 [Analista] Iniciando análise de performance — Nicho: {nicho}")
        print(f"   Período: {periodo}")

        perfis_str = ""
        if perfis_do_usuario:
            perfis_str = f"\n## Perfis do usuário para análise:\n{', '.join(perfis_do_usuario)}"

        performance_section = ""
        if performance_data:
            performance_section = f"""
## Dados de Performance Fornecidos:
{json.dumps(performance_data, ensure_ascii=False, indent=2)}
"""
        else:
            performance_section = """
## Nota: Dados de performance não foram fornecidos diretamente.
Pesquise os perfis do usuário nas redes sociais para coletar dados públicos de engajamento
e faça uma análise baseada nas informações disponíveis.
"""

        user_message = f"""Realize uma análise completa de performance de conteúdo para o nicho de **{nicho}**.

## Período de análise: {periodo}
{perfis_str}
{performance_section}

## Schema de retorno esperado:
{json.dumps(OUTPUT_SCHEMA, ensure_ascii=False, indent=2)}

**IMPORTANTE**: A seção `feedback_para_pesquisador` é CRÍTICA — ela será usada diretamente
pelo Agente Pesquisador para ajustar a estratégia do próximo ciclo. Seja específico e acionável.

Retorne SOMENTE o JSON válido, sem texto adicional."""

        result_text = ""

        tools = [{"type": "web_search_20260209", "name": "web_search"}]
        if perfis_do_usuario:
            # Com perfis, buscamos dados públicos
            pass

        with self.client.messages.stream(
            model=self.model,
            max_tokens=8192,
            thinking={"type": "adaptive"},
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=[{"role": "user", "content": user_message}]
        ) as stream:
            for event in stream:
                if (
                    event.type == "content_block_delta"
                    and hasattr(event.delta, "type")
                    and event.delta.type == "text_delta"
                ):
                    print(event.delta.text, end="", flush=True)
                    result_text += event.delta.text

            final = stream.get_final_message()

        for block in final.content:
            if block.type == "text":
                result_text = block.text
                break

        print("\n✅ [Analista] Análise concluída.")

        analysis_data = self._parse_json(result_text)
        analysis_data["_agent"] = "analyst"
        analysis_data["_nicho"] = nicho
        analysis_data["_periodo"] = periodo
        return analysis_data

    def extract_researcher_feedback(self, analysis_data: dict) -> dict:
        """
        Extrai apenas o feedback relevante para o Agente Pesquisador.

        Args:
            analysis_data: Dados completos da análise

        Returns:
            dict com feedback estruturado para o Pesquisador
        """
        return {
            "fonte": "analyst",
            "periodo_referencia": analysis_data.get("periodo_analisado", ""),
            "padroes": analysis_data.get("padroes_identificados", {}),
            "instrucoes": analysis_data.get("feedback_para_pesquisador", {}),
            "prioridades": [
                a for a in analysis_data.get("acoes_para_proxima_semana", [])
                if a.get("prioridade") == "alta"
            ]
        }

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1]) if len(lines) > 2 else text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            import re
            match = re.search(r'\{[\s\S]*\}', text)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    pass
            return {"raw_response": text, "parse_error": True}
