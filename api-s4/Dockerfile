FROM cgr.dev/chainguard/wolfi-base

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    MODEL_PATH=model/modele.pt

# Les dépendances d'abord, le code ensuite. pip est retiré dans le même RUN :
# il ne reste dans aucune couche de l'image.
COPY requirements.txt ./
RUN apk add --no-cache python-3.12 py3.12-pip \
    && python3.12 -m pip install --no-cache-dir -r requirements.txt \
    && apk del py3.12-pip

# Le modèle est un artefact, pas du code : il a sa propre ligne.
COPY model/modele.pt model/modele_meta.json ./model/
COPY app.py ./

USER 10001:10001

EXPOSE 8000

# Forme shell via sh -c pour lire $PORT ; exec pour que gunicorn soit PID 1.
CMD ["sh", "-c", "exec gunicorn -b 0.0.0.0:${PORT} app:app"]
