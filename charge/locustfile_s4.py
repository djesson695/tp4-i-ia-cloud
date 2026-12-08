"""Charge sur l'API S4 : même scénario qu'en S3, la prédiction envoie une image."""
import os

from locust import HttpUser, between, task

with open(os.environ["IMAGE_CONTROLE_S4"], "rb") as f:
    IMAGE = f.read()


class PosteConsultation(HttpUser):
    wait_time = between(2, 6)

    @task(10)
    def predire(self):
        with self.client.post("/predict",
                              files={"image": ("controle.jpg", IMAGE, "image/jpeg")},
                              name="POST /predict", catch_response=True) as reponse:
            if reponse.status_code == 200:
                reponse.success()
            else:
                reponse.failure(f"statut {reponse.status_code}")

    @task(2)
    def health(self):
        self.client.get("/health", name="GET /health")

    @task(1)
    def info(self):
        self.client.get("/model/info", name="GET /model/info")
