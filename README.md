# MLOps CI/CD/CT Pipeline (Iris ML API)

Практичний проєкт № 4 з дисципліни «DevOps та основи Cloud-застосунків».

Проєкт реалізує замкнений автоматизований цикл **CI/CD/CT** із перевіркою порогу якості моделі (**Quality Gate**):

```text
pull request → webhook → Build & Test (CI) → Train Model (CT) → Quality Gate → Deploy (CD)
```

## Стек та структура проєкту

- **ML-сервіс:** FastAPI, scikit-learn (`LogisticRegression`, датасет Iris), joblib, uvicorn
- **Тести:** pytest (`test_app.py`)
- **CI (GitHub Actions):** `.github/workflows/ci.yaml`
- **Локальна інфраструктура:** Docker Compose (`docker-compose.yaml`), Gitea, Jenkins
- **Конвеєр (Jenkins):** `Jenkinsfile` (CI → CT → Quality Gate → CD)
- **Артефакти моделей (CT):** `/opt/mlops/models/<branch>-<build>/` (`model.joblib`, `metrics.json`)

## Основні файли

- `app.py` — HTTP API сервісу прогнозування (`/health`, `/metrics`, `/predict`)
- `train_app.py` — скрипт навчання моделі та збереження метрик у `MODEL_DIR`
- `quality_gate.py` — перевірка `accuracy >= ACCURACY_THRESHOLD`
- `test_app.py` — модульні тести API
- `Dockerfile` — образ ML-застосунку
- `jenkins/Dockerfile` — образ Jenkins із Docker CLI
- `docker-compose.yaml` — запуск Gitea та Jenkins
- `Jenkinsfile` — декларативний Pipeline
- `.github/workflows/ci.yaml` — workflow для GitHub Actions

---

## Інструкція з запуску та демонстрації роботи

### 1. Запуск локальної інфраструктури (Gitea та Jenkins)

```powershell
docker compose up -d --build
docker ps
```

Після запуску сервіси доступні за адресами:
- **Gitea:** `http://localhost:3000`
- **Jenkins:** `http://localhost:8080`
- **ML API (після деплою):** `http://localhost:8001`

### 2. Перевірка роботи ML-сервісу (CD)

```powershell
curl.exe http://localhost:8001/health
curl.exe http://localhost:8001/metrics
curl.exe -X POST "http://localhost:8001/predict" -H "Content-Type: application/json" -d '{\"sepal_length\": 5.1, \"sepal_width\": 3.5, \"petal_length\": 1.4, \"petal_width\": 0.2}'
```

Очікувана відповідь для `/predict`:

```json
{"class_id":0,"class_name":"setosa"}
```

### 3. Перевірка збережених моделей (етап CT)

Артефакти кожної збірки зберігаються в окремому підкаталозі `/opt/mlops/models/<branch>-<build>`:

```powershell
docker exec jenkins ls -la /opt/mlops/models
docker exec jenkins ls -la /opt/mlops/models/main-5
```

### 4. Демонстрація GitHub Actions (CI)

У проєкті використовуються два remote-репозиторії:
- **`origin`** — локальна Gitea (`http://localhost:3000/rostyslav_ivanov/ml-app.git`)
- **`github`** — GitHub (`https://github.com/rostyslavivanov1-stack/devops-project-4`)

Перевірити налаштовані підключення:

```powershell
git remote -v
```

Запуск CI через Pull Request на **GitHub**:

```powershell
git checkout -b ci/verify-pr
git commit --allow-empty -m "Verify GitHub Actions CI on pull request"
git push -u github ci/verify-pr
```

1. Відкрийте **Pull Request** із гілки `ci/verify-pr` у `main` на GitHub.
2. Перевірте вкладку **Checks / Actions**: workflow `ci / build (pull_request)` автоматично збере Docker-образ і виконає `pytest`.

Щоб оновити основну гілку `main` на GitHub:

```powershell
git checkout main
git add .
git commit -m "Update project"
git push github main
```

### 5. Демонстрація замкненого циклу Gitea → Jenkins та Quality Gate

1. **Успішний сценарій (`ACCURACY_THRESHOLD = "0.90"`):**
   - Модель отримує `accuracy = 0.9667 >= 0.9000`.
   - У логах етапу `Quality Gate` з'являється `QUALITY GATE PASSED: proceeding to deployment.`
   - Контейнер `ml-app-prod` перестворюється з новою версією образу та моделлю.

2. **Сценарій блокування деплою (`ACCURACY_THRESHOLD = "0.99"`):**
   - Перейдіть у робочу гілку, змініть у `Jenkinsfile` значення `ACCURACY_THRESHOLD` на `"0.99"`, закомітьте та запуште в **Gitea**:

```powershell
git checkout -b test-quality-gate
git add Jenkinsfile
git commit -m "Test Quality Gate failure with 0.99 threshold"
git push -u origin test-quality-gate
```

   - Створіть **Pull Request** у Gitea з `test-quality-gate` до `main`.
   - Webhook Gitea автоматично запустить Jenkins Pipeline.
   - Нова модель навчиться і збережеться в `/opt/mlops/models/<branch>-<build>`, але етап `Quality Gate` завершиться з помилкою:
     `QUALITY GATE FAILED: accuracy is below threshold. Deployment aborted.`
   - Етап `Deploy (CD)` не виконається, а в `docker ps` продовжить працювати попередня стабільна версія контейнера (`ml-app-prod`).

3. **Перевірка історії webhook у Gitea:**
   `Репозиторій → Settings → Webhooks → активний хук → Недавні розсилки`.