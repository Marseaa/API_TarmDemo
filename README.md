# 🩺 API de Inferência Médica – Modelo DeepSeek Qwen3 8B Finetunado (para TARM)

Esta API fornece um endpoint HTTP que recebe uma **queixa médica** e retorna **orientações médicas**, usando um modelo local rodando via **llama.cpp**.

O fluxo completo é:

1. **Baixar o modelo finetunado**
2. **Subir o servidor `llama.cpp` (via Docker)**
3. **Subir a API FastAPI (via Docker Compose)**
4. **Chamar o endpoint `/orientacoes` com JSON**

---

# 📥 1. Baixar o modelo (OBRIGATÓRIO)

O modelo DeepSeek finetunado (~15 GB) está disponível em:

👉 **[Download do modelo – deepseek-ft-tarm-demo.gguf](https://drive.google.com/drive/folders/1PgNf-PViLB9t1KOH0GGzQqiEm52UCpju?usp=sharing)**

Após baixar, coloque o arquivo dentro da pasta:

deepseek-ft-tarm-demo/deepseek-ft-tarm-demo/deepseek-ft-tarm-demo.gguf


---

# 🐳 2. Subir o servidor de inferência (llama.cpp)

Este repositório utiliza o container oficial do `llama.cpp` já otimizado com CUDA.

Para iniciar o servidor do modelo:

```bash
docker compose up --build
``` 
---

# 3. Testar a API

Quando tudo estiver carregado, abra:

http://localhost:8000/docs

---

# 4. Testar fora da API

```bash
py cli.py
``` 