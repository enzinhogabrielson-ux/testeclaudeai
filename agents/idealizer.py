"""
Agente Idealizador
------------------
Responsabilidade: Receber os dados de pesquisa do Agente Pesquisador,
fazer uma análise aprofundada e gerar 5 ângulos diferentes para cada tema,
criando oportunidades de conteúdo únicas e diferenciadas.
"""

import json
import anthropic


SYSTEM_PROMPT = """Você é um estrategista de conteúdo criativo especialista em criação viral para redes sociais.
Sua função é analisar pesquisas de mercado e transformar temas populares em ângulos únicos e diferenciados de conteúdo.

Para cada tema identificado, você deve criar 5 ângulos diferentes, considerando:
1. **Ângulo Educativo**: Como ensinar algo valioso sobre o tema
2. **Ângulo Polêmico/Contrário**: Uma perspectiva controversa ou que vai contra o senso comum
3. **Ângulo Inspiracional**: Uma história ou transformação motivadora ligada ao tema
4. **Ângulo Prático/Tutorial**: Passo a passo ou lista de dicas acionáveis
5. **Ângulo Tendência/Novidade**: Conectar o tema a algo atual ou emergente

Para cada ângulo, especifique:
- Título/gancho sugerido
- Plataformas mais adequadas
- Formato recomendado (vídeo, carrossel, thread, etc.)
- Por que esse ângulo tem potencial viral
- Público-alvo específico

Retorne os dados SEMPRE em formato JSON válido conforme o schema fornecido."""


OUTPUT_SCHEMA = {
    "nicho": "string",
    "total_temas_analisados": "integer",
    "angulos_por_tema": [
        {
            "tema": "string",
            "descricao_tema": "string",
            "angulos": [
                {
                    "numero": "1-5",
                    "tipo": "Educativo|Polemico|Inspiracional|Pratico|Tendencia",
                    "titulo_gancho": "string",
                    "descricao": "string",
                    "plataformas_ideais": ["Instagram", "TikTok", "Twitter"],
                    "formato_recomendado": "string",
                    "potencial_viral": "string",
                    "publico_alvo": "string"
                }
            ]
        }
    ],
    "recomendacoes_gerais": ["lista de recomendações estratégicas"]
}


class IdealizerAgent:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"

    def idealize(self, research_data: dict) -> dict:
        """
        Gera 5 ângulos diferentes para cada tema identificado na pesquisa.

        Args:
            research_data: Dados estruturados do Agente Pesquisador

        Returns:
            dict com ângulos de conteúdo para cada tema
        """
        nicho = research_data.get("_nicho") or research_data.get("nicho", "desconhecido")

        print(f"\n💡 [Idealizador] Analisando pesquisa do nicho: {nicho}")

        temas = research_data.get("temas_em_alta", [])
        print(f"   Temas encontrados: {len(temas)}")

        user_message = f"""Analise os dados de pesquisa abaixo e gere 5 ângulos diferenciados para cada tema identificado.

## Dados da Pesquisa:
{json.dumps(research_data, ensure_ascii=False, indent=2)}

## Schema de retorno esperado:
{json.dumps(OUTPUT_SCHEMA, ensure_ascii=False, indent=2)}

Analise PROFUNDAMENTE cada tema e crie ângulos verdadeiramente únicos e criativos que se diferenciem do que os concorrentes já fazem.
Retorne SOMENTE o JSON válido, sem texto adicional antes ou depois."""

        result_text = ""

        with self.client.messages.stream(
            model=self.model,
            max_tokens=8192,
            thinking={"type": "adaptive"},
            system=SYSTEM_PROMPT,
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

        print("\n✅ [Idealizador] Idealização concluída.")

        idealized_data = self._parse_json(result_text)
        idealized_data["_agent"] = "idealizer"
        idealized_data["_nicho"] = nicho
        return idealized_data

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
