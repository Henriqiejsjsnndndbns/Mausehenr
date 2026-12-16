# Controle Web para Mouse e Teclado

Ferramenta adicional dentro do repositório Mausehenr. Não substitui nem altera o `run.py` antigo.

## Instalação e execução

No terminal do Kali Linux:

```bash
sudo apt update
sudo apt install -y git python3
git clone https://github.com/Henriqiejsjsnndndbns/Mausehenr.git
cd Mausehenr/controle-web
python3 mouse_web_kali.py
```

O programa detecta automaticamente a sessão gráfica:

- **X11:** utiliza `xdotool`. Se estiver ausente, o programa oferece instalá-lo.
- **Wayland:** utiliza `ydotool` e `ydotoold`. Se estiverem ausentes, o programa oferece instalá-los. Na primeira inicialização, solicitará sua senha sudo para iniciar o daemon com acesso a `/dev/uinput`.

No Wayland, o daemon cria um dispositivo virtual de mouse e teclado. O programa cria um socket privado no diretório de runtime do usuário, com permissão restrita ao próprio usuário. Não adiciona o usuário ao grupo global `input` e não altera regras permanentes do sistema.

Se o Kali não tiver o dispositivo `/dev/uinput`, verifique se o módulo do kernel está disponível:

```bash
sudo modprobe uinput
ls -l /dev/uinput
```

Se `ydotoold` informar falta de permissão ou não conseguir criar o dispositivo virtual, pare e confira o erro exibido. Não altere permissões globais de dispositivos de entrada.

Depois que o servidor iniciar, abra no navegador do celular o endereço completo exibido no terminal. Celular e notebook precisam estar na mesma rede Wi-Fi.

## Controles

- Arraste o dedo na área grande para mover o ponteiro.
- Use os botões para clique esquerdo, direito, meio e duplo clique.
- Use os botões de rolagem para subir e descer.
- Para digitar, primeiro clique no notebook no campo de destino.
- No celular, ative **Digitação em tempo real** e digite no campo. Também é possível usar **Enviar texto**.

## Requisitos e segurança

- Kali Linux com sessão gráfica X11 ou Wayland.
- Python 3.
- X11: `xdotool`. Wayland: `ydotool`, `ydotoold` e acesso funcional a `/dev/uinput`.
- O servidor usa a porta 8765 por padrão e escuta na rede local.
- O caminho do endereço contém um token aleatório. Não compartilhe esse link.
- Não faça encaminhamento de porta no roteador nem exponha o servidor à internet.
- Pressione Ctrl+C no terminal para encerrar o servidor web. O daemon Wayland pode continuar ativo para reutilização durante a sessão.
