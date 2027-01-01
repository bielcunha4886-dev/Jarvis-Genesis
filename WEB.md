# Genesis Web
Protótipo separado do desktop. Usa a personalidade original e Qwen2.5 1.5B Instruct via Transformers CPU, não llama.cpp. Histórico apenas na sessão; memória SQLite persistente ainda não integrada para evitar misturar dados de usuários. Não possui voz, instalador ou ferramentas desktop.
## Executar
Em hospedagem Python autorizada: pip install -r requirements-web.txt; python web_app.py.
Em hospedagem Docker: usar Dockerfile.web (renomear para Dockerfile se exigido).
O modelo é baixado do Hugging Face no primeiro uso. Requer RAM e espaço suficientes, internet e hospedagem com acesso privado/autenticação. Não exponha conversas privadas em uma instância pública. Não há publicação automática nem garantia de hospedagem gratuita.
