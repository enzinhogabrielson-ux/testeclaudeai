"""
Orquestrador do Sistema de Agentes de Marketing
------------------------------------------------
Conecta os 4 agentes em um fluxo interconectado e autoaperfeiçoável:

  [Pesquisador] → [Idealizador] → [Roteirista]
       ↑                                ↓
  [Analista] ←←←←←←←←←←←←←←←←←←←←←←

O loop se fecha: o Analista retroalimenta o Pesquisador a cada ciclo semanal.
"""

import json
import os
from datetime import datetime
from pathlib import Path

from agents import ResearcherAgent, IdealizerAgent, ScriptwriterAgent, AnalystAgent


class MarketingOrchestrator:
    """
    Orquestra o fluxo completo entre os 4 agentes de marketing.

    Fluxo principal:
        run_content_pipeline() → Pesquisa → Idealização → Roteiros

    Fluxo de análise (semanal):
        run_analysis_cycle() → Análise → Feedback → retroalimenta run_content_pipeline()
    """

    def __init__(
        self,
        api_key: str | None = None,
        output_dir: str = "output",
        custom_framework: str | None = None
    ):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.custom_framework = custom_framework

        # Inicializa os 4 agentes
        self.researcher = ResearcherAgent(api_key=self.api_key)
        self.idealizer = IdealizerAgent(api_key=self.api_key)
        self.scriptwriter = ScriptwriterAgent(
            api_key=self.api_key,
            custom_framework=custom_framework
        )
        self.analyst = AnalystAgent(api_key=self.api_key)

        # Armazena o último feedback do analista para retroalimentação
        self._last_analyst_feedback: dict | None = None

    def run_content_pipeline(
        self,
        nicho: str,
        concorrentes: list[str],
        max_scripts: int = 10,
        use_analyst_feedback: bool = True
    ) -> dict:
        """
        Executa o fluxo completo de criação de conteúdo:
        Pesquisador → Idealizador → Roteirista

        Args:
            nicho: Seu segmento de mercado (ex: "finanças pessoais", "emagrecimento")
            concorrentes: Lista de perfis dos concorrentes para pesquisar
            max_scripts: Quantos roteiros gerar (padrão: 10)
            use_analyst_feedback: Se deve usar o feedback do último ciclo do Analista

        Returns:
            dict com todo o pipeline (pesquisa + ângulos + roteiros)
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        print("\n" + "="*60)
        print("🚀 INICIANDO PIPELINE DE CRIAÇÃO DE CONTEÚDO")
        print("="*60)
        print(f"   Nicho: {nicho}")
        print(f"   Concorrentes: {', '.join(concorrentes)}")
        print(f"   Roteiros a gerar: {max_scripts}")
        print("="*60)

        # Feedback do analista para o pesquisador (loop de melhoria)
        analyst_feedback = None
        if use_analyst_feedback and self._last_analyst_feedback:
            analyst_feedback = self._last_analyst_feedback
            print("\n♻️  Aplicando feedback do Analista para ajustar a pesquisa...")

        # ─── ETAPA 1: PESQUISADOR ───────────────────────────────────────
        print("\n" + "─"*40)
        print("ETAPA 1/3 — PESQUISADOR")
        print("─"*40)
        research_data = self.researcher.research(
            nicho=nicho,
            concorrentes=concorrentes,
            analyst_feedback=analyst_feedback
        )
        self._save_output(research_data, f"research_{timestamp}.json")

        # ─── ETAPA 2: IDEALIZADOR ──────────────────────────────────────
        print("\n" + "─"*40)
        print("ETAPA 2/3 — IDEALIZADOR")
        print("─"*40)
        idealized_data = self.idealizer.idealize(research_data)
        self._save_output(idealized_data, f"idealized_{timestamp}.json")

        # ─── ETAPA 3: ROTEIRISTA ───────────────────────────────────────
        print("\n" + "─"*40)
        print("ETAPA 3/3 — ROTEIRISTA")
        print("─"*40)
        scripts_data = self.scriptwriter.write_scripts(
            idealized_data=idealized_data,
            max_scripts=max_scripts
        )
        self._save_output(scripts_data, f"scripts_{timestamp}.json")

        # Consolida resultados
        full_pipeline = {
            "timestamp": timestamp,
            "nicho": nicho,
            "concorrentes": concorrentes,
            "etapas": {
                "1_pesquisa": research_data,
                "2_idealizacao": idealized_data,
                "3_roteiros": scripts_data
            }
        }
        self._save_output(full_pipeline, f"pipeline_completo_{timestamp}.json")

        # Resumo
        total_roteiros = scripts_data.get("total_roteiros", 0) or len(scripts_data.get("roteiros", []))
        total_temas = idealized_data.get("total_temas_analisados", 0) or len(idealized_data.get("angulos_por_tema", []))

        print("\n" + "="*60)
        print("✅ PIPELINE CONCLUÍDO COM SUCESSO!")
        print("="*60)
        print(f"   📊 Temas pesquisados: {len(research_data.get('temas_em_alta', []))}")
        print(f"   💡 Temas idealizados: {total_temas}")
        print(f"   📝 Roteiros gerados: {total_roteiros}")
        print(f"   💾 Resultados salvos em: {self.output_dir}/")
        print("="*60)

        return full_pipeline

    def run_analysis_cycle(
        self,
        nicho: str,
        perfis_do_usuario: list[str] | None = None,
        performance_data: dict | None = None,
        periodo: str = "última semana"
    ) -> dict:
        """
        Executa o ciclo de análise semanal (fecha o loop do sistema).

        O resultado desta função alimenta o próximo run_content_pipeline()
        automaticamente via self._last_analyst_feedback.

        Args:
            nicho: Seu segmento de mercado
            perfis_do_usuario: Seus perfis nas redes sociais
            performance_data: Dados de métricas (se disponíveis manualmente)
            periodo: Período de análise

        Returns:
            dict com análise completa e feedback estruturado
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        print("\n" + "="*60)
        print("📊 INICIANDO CICLO DE ANÁLISE SEMANAL")
        print("="*60)

        # ─── ANALISTA ─────────────────────────────────────────────────
        analysis_data = self.analyst.analyze(
            nicho=nicho,
            performance_data=performance_data,
            perfis_do_usuario=perfis_do_usuario,
            periodo=periodo
        )
        self._save_output(analysis_data, f"analysis_{timestamp}.json")

        # Extrai e armazena o feedback para o próximo ciclo
        researcher_feedback = self.analyst.extract_researcher_feedback(analysis_data)
        self._last_analyst_feedback = researcher_feedback
        self._save_output(researcher_feedback, f"feedback_pesquisador_{timestamp}.json")

        print("\n" + "="*60)
        print("✅ ANÁLISE CONCLUÍDA — Feedback armazenado para o Pesquisador")
        print("="*60)
        print(f"   📌 Temas para aprofundar: {len(researcher_feedback.get('instrucoes', {}).get('temas_para_aprofundar', []))}")
        print(f"   🚫 Temas para abandonar: {len(researcher_feedback.get('instrucoes', {}).get('temas_para_abandonar', []))}")
        print(f"   ⚡ Ações de alta prioridade: {len(researcher_feedback.get('prioridades', []))}")
        print(f"   ♻️  Feedback salvo — será aplicado no próximo pipeline")
        print("="*60)

        return {
            "analysis": analysis_data,
            "feedback_para_pesquisador": researcher_feedback
        }

    def load_analyst_feedback(self, feedback_file: str):
        """Carrega feedback do analista de um arquivo JSON salvo anteriormente."""
        with open(feedback_file, "r", encoding="utf-8") as f:
            self._last_analyst_feedback = json.load(f)
        print(f"♻️  Feedback do Analista carregado de: {feedback_file}")

    def _save_output(self, data: dict, filename: str):
        """Salva dados em arquivo JSON no diretório de saída."""
        filepath = self.output_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"   💾 Salvo: {filepath}")
