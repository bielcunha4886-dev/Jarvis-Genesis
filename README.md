# J.A.R.V.I.S. Genesis — protótipo de desenvolvimento
Não é uma distribuição final. Windows ainda não testado. Nenhum modelo ou runtime acompanha o pacote.

## Compilação
Em Windows com Python 3.12 instalado no computador de desenvolvimento, execute `build.ps1` pelo PowerShell. Distribua a pasta `dist/JARVIS` inteira. O destinatário não precisa instalar Python para usar o executável compilado.

## Motor
Obtenha uma versão Windows CPU de llama.cpp de https://github.com/ggml-org/llama.cpp/releases e um GGUF compatível de fonte confiável. Sugestões iniciais não pesquisadas nesta sessão: Qwen2.5 1.5B ou 7B Instruct quantizado Q4_K_M. Verifique licenças e hashes publicados antes de usar. Abra Configurar motor e selecione llama-server.exe e o GGUF. Aguarde o carregamento. A conexão é loopback. Não há download automático implementado.

## Uso
Crie conversas, envie mensagens, consulte diagnóstico, adicione memórias explicitamente e faça backups. A leitura usa a voz padrão instalada no Windows. Interromper sinaliza cancelamento, que pode aguardar a próxima parte do stream ou timeout.

## Segurança e limitações
CPU apenas; estimativa de RAM não garante estabilidade. Sem execução de comandos gerados pelo modelo, sem telemetria própria. O runtime escolhido é executado com as permissões do usuário: use apenas binários confiáveis. SQLite não criptografado. Sem instalador gráfico, STT, RAG, restauração gráfica, monitoramento contínuo, ferramentas de automação, seleção automática de modelo, verificação de downloads ou Markdown completo. A interface não foi executada neste ambiente. Não há licença comercial definida para o projeto; verifique licenças de Python, Qt/PySide6, psutil, PyInstaller, llama.cpp e do modelo antes de distribuir. Não use identidade Marvel comercialmente sem autorização.

## Desinstalação
Feche o programa e exclua a pasta distribuída. Para apagar também conversas e memórias, faça backup se desejar e exclua `%LOCALAPPDATA%/Nexorium/Genesis`. Modelos baixados separadamente devem ser removidos separadamente.

## Revisão experimental 1.0.1
Extraia o ZIP inteiro. No Windows x64, abra Iniciar.cmd. O script gráfico tenta preparar Python 3.12.10 por usuário, com verificação Authenticode, e instalar dependências via PyPI. Se a política PowerShell bloquear o script, não desative proteções: solicite revisão ao responsável pelo computador. Não há executável assinado nesta entrega. Mantenha a pasta extraída. Na interface, clique em Instalar motor, consulte os metadados e autorize os downloads. O runtime CPU e modelo GGUF são obtidos dos repositórios oficiais ggml-org e Qwen; hashes publicados são obrigatórios. Se os nomes dos assets mudarem ou não houver hash, a instalação falha de forma explícita. O perfil usa CPU; GPU e VRAM não são usados para aceleração. O modelo pode ocupar vários GiB. O instalador de ambiente não calcula previamente os tamanhos exatos das dependências. A preparação via pip não usa lockfile com hashes. O script Windows e a integração real de inferência não foram executados no ambiente Linux. Reconhecimento de voz, RAG, restauração de backup, monitoramento contínuo e instalador binário continuam pendentes. Para desinstalar, feche a aplicação e remova a pasta extraída; após fazer backup, remova %LOCALAPPDATA%\Nexorium\Genesis para excluir também modelos, ambiente e dados locais. Python instalado por usuário pode aparecer em Aplicativos instalados; desinstale por lá antes de remover a pasta. Não há garantia de funcionamento no Windows até homologação.
