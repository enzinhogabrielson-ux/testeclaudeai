"""
Sistema de Agentes de Marketing com IA
=======================================

4 agentes interconectados que substituem uma equipe de marketing:

  1. 🔍 PESQUISADOR  — Monitora concorrentes nas redes sociais
  2. 💡 IDEALIZADOR  — Gera 5 ângulos para cada tema
  3. ✍️  ROTEIRISTA   — Escreve roteiros virais completos
  4. 📊 ANALISTA     — Analisa performance e fecha o loop

Uso:
    python main.py                    # Roda exemplo com configuração padrão
    python main.py --analysis         # Roda o ciclo de análise semanal
    python main.py --full             # Roda análise + pipeline completo

Configuração:
    Edite as variáveis no bloco CONFIG abaixo ou use variáveis de ambiente.
    Defina ANTHROPIC_API_KEY no seu .env ou ambiente.
"""

import os
import sys
import argparse
from dotenv import load_dotenv

from orchestrator import MarketingOrchestrator

load_dotenv()

# ─────────────────────────────────────────────────────────────────────────────
# ⚙️  CONFIGURAÇÃO — Edite aqui para personalizar seu sistema
# ─────────────────────────────────────────────────────────────────────────────
CONFIG = {
    # Seu segmento de mercado
    "nicho": "finanças pessoais e investimentos",

    # Perfis dos seus principais concorrentes (username ou nome do canal)
    "concorrentes": [
        "Me Poupe",
        "Nathalia Arcuri",
        "Gustavo Cerbasi",
        "Primo Rico",
        "Thiago Nigro"
    ],

    # Seus próprios perfis nas redes sociais (para o Analista)
    "meus_perfis": [
        # "@seu_perfil_instagram",
        # "@seu_perfil_tiktok",
        # "@seu_perfil_twitter",
    ],

    # Quantos roteiros gerar por ciclo
    "max_scripts": 10,

    # Framework de roteiro personalizado (opcional — deixe None para usar o padrão viral)
    # Exemplo: "Gancho > Problema > Agitação > Solução > Prova Social > CTA"
    "framework_personalizado": None,

    # Diretório onde os resultados serão salvos
    "output_dir": "output",
}
# ─────────────────────────────────────────────────────────────────────────────


def run_content_pipeline(orchestrator: MarketingOrchestrator):
    """Executa o pipeline de criação de conteúdo (Pesquisador → Idealizador → Roteirista)."""
    result = orchestrator.run_content_pipeline(
        nicho=CONFIG["nicho"],
        concorrentes=CONFIG["concorrentes"],
        max_scripts=CONFIG["max_scripts"],
        use_analyst_feedback=True
    )

    # Exibe uma prévia dos roteiros gerados
    scripts = result.get("etapas", {}).get("3_roteiros", {}).get("roteiros", [])
    if scripts:
        print("\n📋 PRÉVIA DOS ROTEIROS GERADOS:")
        print("─" * 40)
        for i, script in enumerate(scripts[:3], 1):  # Mostra os 3 primeiros
            print(f"\n{i}. {script.get('tema', 'N/A')} — {script.get('tipo_angulo', '')}")
            gancho = script.get("roteiro", {}).get("gancho", {}).get("texto", "")
            if gancho:
                print(f"   🎣 Gancho: {gancho[:100]}...")
        if len(scripts) > 3:
            print(f"\n   ... e mais {len(scripts) - 3} roteiros! Veja em output/")

    return result


def run_analysis_cycle(orchestrator: MarketingOrchestrator):
    """Executa o ciclo de análise semanal (Analista → feedback para Pesquisador)."""

    # Exemplo de dados de performance que você pode fornecer manualmente
    # (ou deixe None para o agente buscar nas redes sociais)
    performance_data_exemplo = None
    # performance_data_exemplo = {
    #     "posts": [
    #         {
    #             "titulo": "5 erros ao investir",
    #             "plataforma": "Instagram",
    #             "curtidas": 1234,
    #             "comentarios": 89,
    #             "salvamentos": 456,
    #             "alcance": 12000
    #         }
    #     ]
    # }

    result = orchestrator.run_analysis_cycle(
        nicho=CONFIG["nicho"],
        perfis_do_usuario=CONFIG["meus_perfis"] or None,
        performance_data=performance_data_exemplo,
        periodo="última semana"
    )

    # Exibe insights do analista
    feedback = result.get("feedback_para_pesquisador", {}).get("instrucoes", {})
    if feedback:
        print("\n📌 INSIGHTS DO ANALISTA:")
        print("─" * 40)
        temas_ok = feedback.get("temas_para_aprofundar", [])
        if temas_ok:
            print(f"\n✅ Temas que performaram bem: {', '.join(temas_ok[:3])}")
        temas_nao = feedback.get("temas_para_abandonar", [])
        if temas_nao:
            print(f"\n❌ Temas a evitar: {', '.join(temas_nao[:3])}")
        instrucoes = feedback.get("instrucoes_especificas", "")
        if instrucoes:
            print(f"\n📎 Instrução especial: {instrucoes[:200]}...")

    return result


def main():
    parser = argparse.ArgumentParser(description="Sistema de Agentes de Marketing com IA")
    parser.add_argument(
        "--analysis", action="store_true",
        help="Executa apenas o ciclo de análise semanal"
    )
    parser.add_argument(
        "--full", action="store_true",
        help="Executa análise + pipeline completo em sequência"
    )
    parser.add_argument(
        "--pipeline-only", action="store_true",
        help="Executa apenas o pipeline de criação (padrão)"
    )
    args = parser.parse_args()

    # Verifica API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ ANTHROPIC_API_KEY não encontrada!")
        print("   Configure a variável de ambiente ou crie um arquivo .env com:")
        print("   ANTHROPIC_API_KEY=sua_chave_aqui")
        sys.exit(1)

    # Inicializa o orquestrador
    orchestrator = MarketingOrchestrator(
        api_key=api_key,
        output_dir=CONFIG["output_dir"],
        custom_framework=CONFIG["framework_personalizado"]
    )

    if args.full:
        # Análise → Pipeline (fluxo completo com loop fechado)
        print("\n🔄 MODO COMPLETO: Análise + Pipeline")
        run_analysis_cycle(orchestrator)   # Analista gera feedback
        run_content_pipeline(orchestrator)  # Pesquisador usa o feedback

    elif args.analysis:
        # Apenas análise semanal
        run_analysis_cycle(orchestrator)

    else:
        # Apenas pipeline de criação (padrão)
        run_content_pipeline(orchestrator)


if __name__ == "__main__":
    main()
