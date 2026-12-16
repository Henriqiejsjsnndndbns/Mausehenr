# Controle Web do Mouse para Kali Linux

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

O programa detecta a sessão gráfica:

- **X11:** utiliza `xdotool`.
- **Wayland:** utiliza `ydotool` e `ydotoold`, com acesso a `/dev/uinput`.

Se faltar alguma dependência, o programa orienta a instalação. No Wayland, se o dispositivo `/dev/uinput` não existir, pode ser necessário carregar o módulo com `sudo modprobe uinput`. Não altere permissões globais de dispositivos de entrada.

Depois que o servidor iniciar, abra no navegador do celular o endereço completo exibido no terminal. Celular e notebook precisam estar na mesma rede Wi-Fi.

## Controles

- Arraste o dedo na área grande para mover a setinha do mouse.
- Toque em **Clique esquerdo** para selecionar.
- Toque em **Clique direito** para abrir o menu de contexto.

Não há teclado remoto, digitação, rolagem ou outros controles.

## Segurança

- O servidor usa a porta 8765 por padrão e escuta na rede local.
- O endereço contém um token aleatório. Não compartilhe esse link.
- Não faça encaminhamento de porta no roteador nem exponha o servidor à internet.
- Pressione Ctrl+C no terminal para encerrar o servidor web.
