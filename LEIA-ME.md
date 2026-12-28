# OpenFrame • Guia em português

## Primeiro teste

1. Extraia a pasta inteira para um local gravável. Se recebeu a cena pronta na pasta Exemplo, abra Exemplo/scene.blend. Mantenha dialogue.wav ao lado dela.
2. Pressione Espaço para ver o movimento. A prévia sólida simplifica luz e material. Use o zero do teclado numérico para a câmera e F12 para renderizar um quadro.
3. Para reconstruir a cena, abra Demo-Windows.bat. O script usa o Blender local e cria uma nova pasta em build. Se o programa estiver fora do PATH e de Program Files, veja os comandos no README.
4. Para obter MP4, instale FFmpeg com libx264, AAC e libass no PATH. Use Render-Windows.bat para uma prévia em CPU. O comando gera a versão limpa e a legendada em build/scene-preview. Ele também aceita um JSON arrastado para o atalho.

O teste é um robô de 5,4 segundos. O personagem é construído por código e tem uma fala sintética de demonstração. A prévia de 324 × 576 usa 6 amostras e luz direta. A cena pronta está configurada em 1080 × 1920, 16 amostras, 4 reflexões máximas no total e CPU. Verifique o denoiser disponível no seu Blender antes de ativá-lo. Os testes desta versão foram feitos no Linux com Blender 4.3.2. Os atalhos Windows e a aceleração OptiX precisam de validação no seu computador.

## Transformar em ferramenta do seu canal

Faça uma cópia de demo/scene.json. Os caminhos são relativos ao novo JSON. Para importar seu cenário, inclua o campo `"blend": "minha-base.blend"` dentro das chaves principais. Use uma cópia de confiança com os objetos nomeados. O arquivo base permanece intacto. Se usar outra cena, retire os controles do robô e substitua pelos seus.

- **shots** indica quando usar cada câmera já existente. Sem essa lista, vale a câmera da cena base. A primeira troca deve começar no instante zero.
- **tracks** anima objetos em posição, escala e rotação Euler. Cada par em keys indica segundos e valor absoluto. Para graus, use rotation_degrees.
- **mouths** indica o objeto da boca, o eixo de escala que abre a boca, o ganho e os números de ordem das falas do SRT. O primeiro bloco é 1. Use só os blocos de diálogo do personagem. Se omitir cues, toda a narração movimentará essa boca.
- **audio** aceita WAV mono PCM de 16 bits ou MP3 via FFmpeg. A duração declarada deve acompanhar o áudio, com diferença máxima aproximada de um quadro. Para vozes sobrepostas ou música, prefira a voz isolada. O MP4 utiliza somente essa faixa.
- **captions** aponta para um SRT em UTF-8. Cada bloco cria um marcador no Blender. O texto aparece no MP4 legendado. Confira cortes de linha e posição das letras antes de publicar.

Exemplo de lote no terminal, com Python e Blender no PATH, usando dois planos seus e duas pastas de saída independentes.

```sh
python run.py episodio01.json episodio02.json -o build/temporada --render --scale 100 --samples 16 --bounces 4 --optix --denoise
```

Teste OptiX e redução de ruído em um trecho curto antes de usar o lote. Caso falte suporte, tire os dois últimos parâmetros. Repita com `--resume` para continuar um trabalho interrompido. Se mudou a cena ou os arquivos de entrada, escolha outra pasta de saída. Evite executar dois processos na mesma pasta. A opção --resume reaproveita os PNGs já finalizados.

A economia de uso de IA vem de repetir operações locais. O trabalho criativo de construir cenários, escolher expressões, ajustar contato entre objetos e revisar a montagem continua necessário. Este projeto não acessa Claude ou ChatGPT.

## Antes de compartilhar

Para distribuir apenas o código, use a pasta OpenFrame. O código e a geometria do exemplo usam a licença GPL-3.0-or-later. Confira os direitos sobre qualquer material que você adicionar. Mantenha as pastas de produção, as vozes particulares e os arquivos .blend fora do repositório público. O projeto é independente e está em fase experimental.
