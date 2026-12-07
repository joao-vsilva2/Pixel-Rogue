import json
import os
from config import TOTAL_FASES, SAVE_FILE


class SaveManager:
    def __init__(self):
        self.dados = {
            "fase_desbloqueada": 1,
            "estrelas": {str(i): 0 for i in range(1, TOTAL_FASES + 1)},
            "recorde": 0,
        }
        self.carregar()

    def carregar(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r", encoding="utf-8") as f:
                    salvo = json.load(f)
                    self.dados["fase_desbloqueada"] = max(
                        1, min(TOTAL_FASES, salvo.get("fase_desbloqueada", 1))
                    )
                    estrelas_salvas = salvo.get("estrelas", {})
                    for i in range(1, TOTAL_FASES + 1):
                        self.dados["estrelas"][str(i)] = int(estrelas_salvas.get(str(i), 0))
                    self.dados["recorde"] = int(salvo.get("recorde", 0))
            except Exception as e:
                print("Erro ao carregar save:", e)

    def salvar(self, pontuacao_atual=0):
        self.dados["recorde"] = max(self.dados["recorde"], pontuacao_atual)
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.dados, f, indent=4)
        except Exception as e:
            print("Erro ao salvar progresso:", e)

    def registrar_conclusao_fase(self, nivel, estrelas, pontuacao_atual):
        estrelas_anteriores = self.dados["estrelas"].get(str(nivel), 0)
        if estrelas > estrelas_anteriores:
            self.dados["estrelas"][str(nivel)] = estrelas

        if nivel < TOTAL_FASES and self.dados["fase_desbloqueada"] < nivel + 1:
            self.dados["fase_desbloqueada"] = nivel + 1

        self.salvar(pontuacao_atual)

    @property
    def fase_desbloqueada(self):
        return self.dados["fase_desbloqueada"]

    @property
    def recorde(self):
        return self.dados["recorde"]

    @property
    def total_estrelas(self):
        return sum(self.dados["estrelas"].values())

    def estrelas_da_fase(self, num_fase):
        return self.dados["estrelas"].get(str(num_fase), 0)