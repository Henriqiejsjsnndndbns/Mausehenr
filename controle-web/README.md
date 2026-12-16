# Controle Web para Mouse e Teclado

Ferramenta adicional dentro do repositório Mausehenr. Não altera nem substitui o `run.py` original.

## Executar no Kali Linux

Abra um terminal dentro do desktop gráfico X11 e execute:

```bash
python3 mouse_web_kali.py
```

Se `xdotool` estiver ausente, o script perguntará antes de instalar via `sudo apt-get`.

Abra no navegador do celular o endereço com token exibido no terminal. Celular e notebook precisam estar na mesma rede Wi-Fi.

## Recursos
- Touchpad para mover o ponteiro.
- Clique esquerdo, direito, meio e duplo clique.
- Rolagem vertical.
- Digitação remota no campo que estiver em foco no notebook.
- Modo de digitação em tempo real com ativação explícita.

## Requisitos e segurança
- Kali Linux com sessão gráfica X11 e variável `DISPLAY` definida.
- Wayland não é suportado nesta versão.
- O servidor escuta na rede local, na porta 8765 por padrão.
- O caminho do endereço contém um token aleatório. Não compartilhe esse link.
- Não exponha a porta à internet nem configure encaminhamento no roteador.
- Antes de digitar remotamente, selecione no notebook o campo de destino.
