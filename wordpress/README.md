# O que a hospedagem consegue acelerar no WordPress?

[Estudo da ZenHost](https://zenhost.com.br/estudos/cache-wordpress#laboratorio) de 27/12/2026. O conjunto mede uma instalação experimental. A ZenHost vende hospedagem e faz parte da Veddu. Não usamos dados de clientes, páginas de concorrentes ou contas de produção.

| Perfil | Visita | LCP com HTML dinâmico | LCP com HTML em cache |
|---|---|---:|---:|
| Computador | Primeira | 134 ms | 98 ms |
| Computador | Retorno | 100 ms | 62 ms |
| Celular simulado | Primeira | 144 ms | 98 ms |
| Celular simulado | Retorno | 98 ms | 64 ms |

Medianas de dez observações por célula. O maior elemento foi typewriter.webp em todas as visitas. Na primeira visita, as três imagens foram transferidas. No retorno, o Chrome reutilizou as três. A soma estimada do documento e dos recursos da mesma origem passou de 327.511 para 30.043 bytes. O servidor continuou entregando o HTML. Leituras de até 1.140 ms foram preservadas. Não extrapole para um plano comercial, rede móvel real ou WordPress com plugins de loja.

## Para agências

Baixe o [kit para agências](https://zenhost.com.br/estudos/wordpress-laboratorio/kit-agencias.zip), extraia o ZIP e abra planilha.html localmente. A planilha calcula medianas, diferença e variação e exporta CSV. O roteiro inclui testes, reversão e relatório para o cliente. Não publique dados do cliente neste repositório.

## Como repetir o laboratório

Use uma máquina de testes Linux x86-64 com Docker, Bash, curl e OpenSSL. Os contêineres usam uma rede interna sem portas publicadas. A pasta de trabalho recebe uma instalação isolada, dados temporários e credenciais aleatórias locais. Nunca execute em uma instalação existente ou publique a pasta de trabalho.

1. Crie um diretório vazio e privado fora do repositório. Copie apenas laboratorio.sh e ensaio.php. Confira os arquivos e rode `bash laboratorio.sh`. A imagem do servidor e a do banco ficam fixadas por digest. O script valida o pacote do WordPress, cria uma página de teste e aquece o cache. Confirme a sequência no-cache, miss, hit. O aviso sobre sendmail ausente pode aparecer na instalação. Não há serviço de envio no laboratório.
2. No computador de medição, use a saída do script no comando `ssh -N -L 127.0.0.1:18371:IP_INTERNO:80 usuario@maquina-de-teste`, substituindo IP_INTERNO pelo IP do contêiner e informando o host do laboratório. Mantenha o túnel aberto. O navegador abre somente o endereço local fixado no script.
3. Tenha Chrome e Python 3.13 disponíveis. No diretório dos scripts rode `python -m pip install playwright==1.62.0`. Verifique oito visitas com `python medir.py piloto piloto`. Para a série de 80, rode `python medir.py minha-coleta`. Use um nome de pasta novo. Se o cache expirar, aqueça a cópia de novo antes de reiniciar. Os valores dependem da máquina e da rede.
4. Encerre o túnel. Apenas na máquina descartável do teste, remova os dois contêineres criados com `docker rm -fv zhwp31lab zhwp31db` e a rede com `docker network rm zhwp31lab`. Descarte a pasta isolada com as credenciais ao final.

## Método e limites

OpenLiteSpeed 1.9.6, PHP 8.2.37, MariaDB 11.4.14, WordPress 7.2, tema Twenty Twenty-Five 1.6 e modelo próprio em ensaio.php. Três imagens WebP do tema e formulário inativo. Limites de CPU e memória em laboratorio.sh. Conexão por túnel SSH. Windows, Chrome 159 sem interface, 1366 × 768 e 390 × 844 com emulação móvel, escala 1, sem limitação artificial de rede. Nenhum teste de carga. O ensaio usa a camada de cache do servidor e dispensa o plugin LiteSpeed Cache.

Em cada perfil, dez pares com ordem alternada. Em cada metade do par, contexto limpo, primeira visita e retorno. A lógica confere o estado de cada resposta e a reutilização dos arquivos. Na rota dinâmica, o cabeçalho no-cache da aplicação acompanha um identificador novo. Na cópia, o [cabeçalho hit](https://docs.litespeedtech.com/lscache/lscwp/installation/) acompanha um identificador repetido. No piloto identificamos que o antivírus local adicionou um identificador variável ao script dele. Na comparação do HTML normalizamos só esse parâmetro. Mantivemos a proteção ativa. Os tempos podem incluir efeitos da rede, do computador e desse software.

O arquivo visitas.csv contém horário UTC, perfil, par, ordem do servidor, estado do cache, visita (1 ou 2), primeiro byte desde o início da navegação (ttfb_ms), maior conteúdo visível (lcp_ms), elemento, fim do evento load (load_ms), bytes estimados pelas APIs do Chrome sem favicon ou recursos externos, imagens, reutilizações e versão. O LCP é a última observação até pelo menos 550 ms depois de detectar um candidato após o carregamento. A imagem pode aparecer depois do evento load. Os tempos estão em milissegundos. serie.json inclui as versões e o intervalo de coleta. Não houve falha nas 80 visitas da série final. Pilotos e reprodução separada ficaram fora. A série de 20 visitas de 20/12 usa outra página e outro método.
