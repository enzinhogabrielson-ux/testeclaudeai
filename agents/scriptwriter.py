"""
Agente Roteirista
-----------------
Responsabilidade: Receber os ângulos de conteúdo do Agente Idealizador e
escrever roteiros virais completos seguindo o framework de roteiro viral.

Framework de Roteiro Viral utilizado:
1. GANCHO (0-3 segundos): Frase ou cena que para o scroll
2. PROBLEMA/TENSÃO: Cria identificação e curiosidade
3. DESENVOLVIMENTO: Entrega valor real e progressivo
4. VIRADA/INSIGHT: O momento "ahá" que faz o usuário querer compartilhar
5. CTA (Call to Action): Instrução clara do que fazer a seguir
"""

import json
import anthropic


SYSTEM_PROMPT = """Você é um roteirista especialista em conteúdo viral para redes sociais, com domínio total
do framework de roteiros que geram engajamento massivo.

Você escreve roteiros seguindo o Framework Viral de 5 etapas:

**FRAMEWORK VIRAL:**
1. 🎣 GANCHO (0-3 segundos)
   - Uma frase, pergunta ou afirmação chocante que para o scroll
   - Deve criar curiosidade imediata ou identificação forte
   - Exemplos: "Você está fazendo X errado", "Ninguém te conta isso sobre Y", "Eu fiz Z e aconteceu..."

2. ⚡ PROBLEMA/TENSÃO
   - Amplia a dor ou curiosidade despertada pelo gancho
   - Cria identificação com o público-alvo
   - Faz a pessoa pensar "isso é exatamente o que eu vivo"

3. 📈 DESENVOLVIMENTO
   - Entrega valor real de forma progressiva
   - Informações, passos, revelações que justificam o tempo do espectador
   - Cada parte deve fazer querer continuar até o fim

4. 💥 VIRADA/INSIGHT
   - O momento "ahá" ou reviravolta inesperada
   - O ponto que faz o usuário querer salvar ou compartilhar
   - Pode ser uma revelação, resultado surpreendente, ou perspectiva nova

5. 📣 CTA (Call to Action)
   - Instrução clara e específica do que fazer
   - Pode ser: salvar, comentar, seguir, compartilhar, acessar link
   - Conectado ao objetivo do conteúdo

Adapte o roteiro para cada plataforma:
- **TikTok/Reels**: Tom conversacional, energia alta, linguagem jovem
- **YouTube Shorts**: Pode ser um pouco mais elaborado, mas ainda rápido
- **Twitter/X**: Threads com ganchos em cada tweet, storytelling textual
- **Instagram Carrossel**: Slide 1 = gancho, cada slide = um ponto, último = CTA

Retorne os dados SEMPRE em formato JSON válido."""


VIRAL_FRAMEWORK = {
    "nome": "Framework Viral de 5 Etapas",
    "etapas": [
        "1. GANCHO (0-3s): Para o scroll",
        "2. PROBLEMA/TENSÃO: Gera identificação",
        "3. DESENVOLVIMENTO: Entrega valor",
        "4. VIRADA/INSIGHT: Momento 'ahá'",
        "5. CTA: Ação clara"
    ]
}

OUTPUT_SCHEMA = {
    "nicho": "string",
    "total_roteiros": "integer",
    "roteiros": [
        {
            "id": "integer",
            "tema": "string",
            "angulo": "string",
            "tipo_angulo": "Educativo|Polemico|Inspiracional|Pratico|Tendencia",
            "plataforma_principal": "string",
            "formato": "string",
            "duracao_estimada": "string",
            "roteiro": {
                "gancho": {
                    "texto": "string",
                    "notas_de_producao": "string"
                },
                "problema_tensao": {
                    "texto": "string",
                    "notas_de_producao": "string"
                },
                "desenvolvimento": {
                    "texto": "string",
                    "notas_de_producao": "string"
                },
                "virada_insight": {
                    "texto": "string",
                    "notas_de_producao": "string"
                },
                "cta": {
                    "texto": "string",
                    "notas_de_producao": "string"
                }
            },
            "legenda_sugerida": "string",
            "hashtags_sugeridas": ["lista de hashtags"],
            "dicas_de_edicao": ["lista de dicas visuais/sonoras"]
        }
    ]
}


class ScriptwriterAgent:
    def __init__(self, api_key: str | None = None, custom_framework: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.custom_framework = custom_framework  # Framework personalizado do usuário

    def write_scripts(
        self,
        idealized_data: dict,
        max_scripts: int = 10
    ) -> dict:
        """
        Escreve roteiros virais para os ângulos de conteúdo.

        Args:
            idealized_data: Dados do Agente Idealizador com ângulos por tema
            max_scripts: Número máximo de roteiros a gerar

        Returns:
            dict com roteiros estruturados prontos para produção
        """
        nicho = idealized_data.get("_nicho") or idealized_data.get("nicho", "desconhecido")

        print(f"\n✍️  [Roteirista] Escrevendo roteiros virais para: {nicho}")

        framework_section = ""
        if self.custom_framework:
            framework_section = f"""
## Framework Personalizado do Usuário:
{self.custom_framework}

Priorize este framework personalizado sobre o padrão ao escrever os roteiros.
"""

        user_message = f"""Escreva roteiros virais para os ângulos de conteúdo abaixo, utilizando o Framework Viral de 5 Etapas.

## Dados dos Ângulos (do Agente Idealizador):
{json.dumps(idealized_data, ensure_ascii=False, indent=2)}

## Limite: Escreva até {max_scripts} roteiros (priorize os ângulos com maior potencial viral).
{framework_section}

## Schema de retorno:
{json.dumps(OUTPUT_SCHEMA, ensure_ascii=False, indent=2)}

Escreva roteiros COMPLETOS e PRONTOS PARA PRODUÇÃO, com cada etapa do framework bem desenvolvida.
Os roteiros devem ser autênticos, naturais e adaptados para cada plataforma.
Retorne SOMENTE o JSON válido, sem texto adicional."""

        result_text = ""

        with self.client.messages.stream(
            model=self.model,
            max_tokens=16000,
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

        print("\n✅ [Roteirista] Roteiros concluídos.")

        scripts_data = self._parse_json(result_text)
        scripts_data["_agent"] = "scriptwriter"
        scripts_data["_nicho"] = nicho
        scripts_data["_framework"] = VIRAL_FRAMEWORK
        return scripts_data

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
