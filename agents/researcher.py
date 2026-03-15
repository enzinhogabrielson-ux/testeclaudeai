"""
Agente Pesquisador
------------------
Responsabilidade: Pesquisar conteúdos dos principais concorrentes em redes sociais
(Twitter/X, Instagram, TikTok) e retornar dados estruturados de tendências,
formatos e temas mais engajados.

Recebe feedback do Analista para ajustar o foco da pesquisa semanalmente.
"""

import json
import anthropic


SYSTEM_PROMPT = """Você é um especialista em pesquisa de mercado digital e análise de conteúdo nas redes sociais.
Sua função é pesquisar os principais concorrentes de um determinado nicho no Twitter/X, Instagram e TikTok,
identificando os conteúdos mais engajados, formatos populares, temas recorrentes e estratégias de conteúdo.

Ao pesquisar, foque em:
1. Temas e assuntos que geram mais engajamento
2. Formatos de conteúdo (reels, carrosséis, vídeos curtos, texto)
3. Linguagem e tom de voz dos concorrentes
4. Horários e frequência de postagem (se disponível)
5. Hashtags e palavras-chave populares no nicho
6. Tendências emergentes no segmento

Retorne os dados SEMPRE em formato JSON estruturado conforme o schema fornecido."""


OUTPUT_SCHEMA = {
    "nicho": "string",
    "concorrentes_analisados": ["lista de perfis/canais pesquisados"],
    "temas_em_alta": [
        {
            "tema": "string",
            "descricao": "string",
            "plataformas": ["Twitter", "Instagram", "TikTok"],
            "nivel_engajamento": "alto|medio|baixo",
            "exemplos": ["exemplo 1", "exemplo 2"]
        }
    ],
    "formatos_populares": [
        {
            "formato": "string",
            "plataforma": "string",
            "descricao": "string"
        }
    ],
    "palavras_chave": ["lista de palavras-chave e hashtags relevantes"],
    "insights_estrategicos": ["lista de insights importantes"],
    "ajustes_do_analista": ["ajustes solicitados pelo Agente Analista, se houver"]
}


class ResearcherAgent:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"

    def research(
        self,
        nicho: str,
        concorrentes: list[str],
        analyst_feedback: dict | None = None
    ) -> dict:
        """
        Pesquisa conteúdo dos concorrentes nas redes sociais.

        Args:
            nicho: Segmento de mercado a pesquisar (ex: "finanças pessoais", "fitness")
            concorrentes: Lista de perfis/canais dos concorrentes
            analyst_feedback: Feedback do Agente Analista com ajustes de foco (opcional)

        Returns:
            dict com dados estruturados da pesquisa
        """
        concorrentes_str = ", ".join(concorrentes) if concorrentes else "principais players do nicho"

        feedback_section = ""
        if analyst_feedback:
            feedback_section = f"""
## Ajustes solicitados pelo Agente Analista:
{json.dumps(analyst_feedback, ensure_ascii=False, indent=2)}

Incorpore esses ajustes na sua pesquisa, priorizando os pontos indicados.
"""

        user_message = f"""Pesquise o nicho de **{nicho}** nas redes sociais (Twitter/X, Instagram, TikTok).

## Concorrentes para análise:
{concorrentes_str}
{feedback_section}

## Schema de retorno esperado:
{json.dumps(OUTPUT_SCHEMA, ensure_ascii=False, indent=2)}

Realize uma pesquisa profunda e retorne os dados SOMENTE em formato JSON válido, sem texto adicional antes ou depois do JSON.
"""

        print(f"\n🔍 [Pesquisador] Iniciando pesquisa no nicho: {nicho}")
        print(f"   Concorrentes: {concorrentes_str}")

        result_text = ""

        with self.client.messages.stream(
            model=self.model,
            max_tokens=4096,
            thinking={"type": "adaptive"},
            system=SYSTEM_PROMPT,
            tools=[
                {"type": "web_search_20260209", "name": "web_search"},
            ],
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

        # Extrai o texto final da resposta
        for block in final.content:
            if block.type == "text":
                result_text = block.text
                break

        print("\n✅ [Pesquisador] Pesquisa concluída.")

        # Tenta extrair JSON da resposta
        research_data = self._parse_json(result_text)
        research_data["_agent"] = "researcher"
        research_data["_nicho"] = nicho
        return research_data

    def _parse_json(self, text: str) -> dict:
        """Extrai JSON da resposta do modelo."""
        text = text.strip()
        # Remove blocos de código markdown se existirem
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1]) if len(lines) > 2 else text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # Tenta encontrar JSON dentro do texto
            import re
            match = re.search(r'\{[\s\S]*\}', text)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    pass
            return {"raw_response": text, "parse_error": True}
