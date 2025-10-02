import streamlit as st
import segno
from PIL import Image, ImageDraw
import io
import base64
from datetime import datetime

# Configuração da página
st.set_page_config(
    page_title="Gerador de QR Code Cósmico",
    page_icon="🌌",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# CSS personalizado com tema cósmico melhorado
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;700&display=swap');
    
    .main {
        background: #0F0116;
        background-image: radial-gradient(circle at 10% 20%, rgba(118, 42, 230, 0.3) 0%, transparent 40%),
                          radial-gradient(circle at 80% 90%, rgba(42, 94, 230, 0.3) 0%, transparent 40%);
        color: white;
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: transparent;
    }
    
    .title-text {
        background: linear-gradient(145deg, #762AE6, #2A5EE6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-align: center;
        font-weight: 700;
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
    
    .subtitle-text {
        color: #C4B5FD;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .stTextArea textarea, .stTextInput input {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(118, 42, 230, 0.5) !important;
        color: white !important;
        border-radius: 0.5rem;
        transition: all 0.3s ease;
    }
    
    .stTextArea textarea:focus, .stTextInput input:focus {
        outline: none;
        box-shadow: 0 0 0 2px rgba(42, 94, 230, 0.6);
    }
    
    .stButton button {
        background: linear-gradient(145deg, #762AE6, #2A5EE6);
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.75rem 2rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s ease;
        font-size: 1.1rem;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 0 15px 2px rgba(118, 42, 230, 0.7), 0 0 25px 5px rgba(42, 94, 230, 0.5);
    }
    
    .qr-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 1rem;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 0.5rem;
        margin: 1rem 0;
        border: 4px solid white;
    }
    
    .download-btn {
        background: linear-gradient(145deg, #10B981, #059669);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 0.5rem;
        text-decoration: none;
        display: inline-block;
        margin: 0.5rem;
        transition: all 0.3s ease;
        font-weight: 600;
        border: none;
        cursor: pointer;
    }
    
    .download-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.5);
        color: white;
        text-decoration: none;
    }
    
    .info-box {
        background: rgba(59, 130, 246, 0.1);
        border-left: 4px solid #3B82F6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    
    .file-upload-area {
        background: rgba(255, 255, 255, 0.05);
        border: 2px dashed rgba(118, 42, 230, 0.5);
        padding: 2rem;
        text-align: center;
        border-radius: 0.5rem;
        transition: all 0.3s ease;
        cursor: pointer;
    }
    
    .file-upload-area:hover {
        background: rgba(118, 42, 230, 0.1);
        border-color: #762AE6;
    }
    
    .color-picker-container {
        background: rgba(255, 255, 255, 0.05);
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid rgba(118, 42, 230, 0.3);
    }
    
    .stRadio > div {
        background: rgba(255, 255, 255, 0.05);
        padding: 0.5rem;
        border-radius: 0.5rem;
        border: 1px solid rgba(118, 42, 230, 0.3);
    }
    
    .stRadio label {
        color: white !important;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

def generate_qr_code_segno(data, color_dark="#0F0116", color_light="#FFFFFF", logo_image=None):
    """Gera QR Code usando segno - CORREÇÃO DO MÉTODO to_pil()"""
    try:
        # Criar QR code com segno
        qr = segno.make(data, error='H')
        
        # CORREÇÃO: Usar save() para BytesIO e depois abrir com PIL
        buffer = io.BytesIO()
        qr.save(
            buffer,
            kind='png',
            scale=10,
            dark=color_dark,
            light=color_light,
            border=4
        )
        buffer.seek(0)
        qr_img = Image.open(buffer).convert('RGB')
        
        # Adicionar logo se fornecido
        if logo_image:
            # Redimensionar logo para caber no QR code
            qr_width, qr_height = qr_img.size
            logo_size = min(qr_width, qr_height) // 4
            
            logo_resized = logo_image.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
            
            # Calcular posição para centralizar o logo
            pos = ((qr_width - logo_size) // 2, (qr_height - logo_size) // 2)
            
            # Criar uma máscara circular para o logo
            mask = Image.new("L", (logo_size, logo_size), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, logo_size, logo_size), fill=255)
            
            # Colar o logo no QR code
            qr_img.paste(logo_resized, pos, mask)
        
        return qr_img
        
    except Exception as e:
        st.error(f"Erro na geração do QR Code: {str(e)}")
        return None

def get_image_download_link(img, filename, text):
    """Gera link de download para a imagem"""
    try:
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        href = f'<a href="data:image/png;base64,{img_str}" download="{filename}" class="download-btn">{text}</a>'
        return href
    except Exception as e:
        st.error(f"Erro ao criar link de download: {str(e)}")
        return ""

def get_content_based_on_type(input_type, text_input, url_input, tel_input, email_input, wifi_ssid, wifi_pass):
    """Retorna o conteúdo formatado baseado no tipo selecionado"""
    try:
        if input_type == "Texto":
            return text_input
        elif input_type == "URL":
            if url_input and not url_input.startswith(('http://', 'https://')):
                return f"https://{url_input}"
            return url_input if url_input else ""
        elif input_type == "Telefone":
            return f"tel:{tel_input}" if tel_input else ""
        elif input_type == "E-mail":
            return f"mailto:{email_input}" if email_input else ""
        elif input_type == "Wi-Fi":
            if wifi_ssid:
                if wifi_pass:
                    return f"WIFI:T:WPA;S:{wifi_ssid};P:{wifi_pass};;"
                else:
                    return f"WIFI:T:nopass;S:{wifi_ssid};;"
            return ""
        return ""
    except Exception as e:
        st.error(f"Erro ao processar conteúdo: {str(e)}")
        return ""

def validate_content(input_type, content):
    """Valida se o conteúdo é válido para geração do QR Code"""
    if not content or content.strip() == "":
        return False
    
    if input_type == "URL":
        return len(content) > 5
    elif input_type == "Telefone":
        return content.startswith('tel:') and len(content) > 6
    elif input_type == "E-mail":
        return content.startswith('mailto:') and '@' in content
    elif input_type == "Wi-Fi":
        return content.startswith('WIFI:')
    
    return len(content.strip()) > 0

def main():
    # Header cósmico
    st.markdown('<h1 class="title-text">🌌 Gerador de QR Code Cósmico</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle-text">Transforme informações em portais dimensionais</p>', unsafe_allow_html=True)
    
    # Inicializar session state
    if 'logo_image' not in st.session_state:
        st.session_state.logo_image = None
    
    # Seção de entrada de dados
    st.subheader("📝 Conteúdo do QR Code")
    
    # Tipo de conteúdo com radio buttons
    input_type = st.radio(
        "Tipo de conteúdo:",
        ["Texto", "URL", "Telefone", "E-mail", "Wi-Fi"],
        horizontal=True,
        key="content_type"
    )
    
    # Inputs dinâmicos baseados no tipo selecionado
    text_input = ""
    url_input = ""
    tel_input = ""
    email_input = ""
    wifi_ssid = ""
    wifi_pass = ""
    
    if input_type == "Texto":
        text_input = st.text_area(
            "Digite seu texto:",
            placeholder="Digite qualquer texto, mensagem ou informação...",
            height=100,
            key="text_input"
        )
    elif input_type == "URL":
        url_input = st.text_input(
            "URL:",
            placeholder="https://exemplo.com",
            key="url_input"
        )
    elif input_type == "Telefone":
        tel_input = st.text_input(
            "Número de telefone:",
            placeholder="+5511999999999",
            key="tel_input",
            value="+5521993356195"
        )
    elif input_type == "E-mail":
        email_input = st.text_input(
            "E-mail:",
            placeholder="seu@email.com",
            key="email_input"
        )
    elif input_type == "Wi-Fi":
        col1, col2 = st.columns(2)
        with col1:
            wifi_ssid = st.text_input(
                "Nome da rede (SSID):",
                placeholder="MinhaRedeWiFi",
                key="wifi_ssid"
            )
        with col2:
            wifi_pass = st.text_input(
                "Senha:",
                type="password",
                placeholder="Deixe em branco para rede aberta",
                key="wifi_pass"
            )
    
    # Personalização do QR Code
    st.subheader("🎨 Personalização")
    
    with st.container():
        st.markdown('<div class="color-picker-container">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            color_dark = st.color_picker("Cor Escura", "#0F0116", key="color_dark")
        with col2:
            color_light = st.color_picker("Cor Clara", "#FFFFFF", key="color_light")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Upload de imagem personalizada
    st.subheader("🖼️ Imagem Personalizada")
    
    st.markdown('<div class="file-upload-area">', unsafe_allow_html=True)
    uploaded_logo = st.file_uploader(
        "Clique para fazer upload do seu logo",
        type=['png', 'jpg', 'jpeg'],
        help="A imagem será centralizada no QR Code",
        key="logo_uploader",
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Processar imagem carregada
    logo_image = None
    if uploaded_logo is not None:
        try:
            logo_image = Image.open(uploaded_logo)
            st.success("✅ Imagem carregada com sucesso!")
            st.image(logo_image, caption="Sua imagem", width=150)
            st.session_state.logo_image = logo_image
        except Exception as e:
            st.error(f"❌ Erro ao carregar imagem: {str(e)}")
    
    # Botão de geração
    if st.button("✨ Gerar QR Code Cósmico", use_container_width=True, key="generate_btn"):
        # Obter conteúdo baseado no tipo
        content = get_content_based_on_type(
            input_type, text_input, url_input, tel_input, 
            email_input, wifi_ssid, wifi_pass
        )
        
        if validate_content(input_type, content):
            try:
                # Gera QR Code
                with st.spinner("🌌 Criando portal dimensional..."):
                    qr_img = generate_qr_code_segno(content, color_dark, color_light, st.session_state.logo_image)
                
                if qr_img:
                    # Exibe QR Code
                    st.subheader("🔮 Seu QR Code Gerado")
                    st.markdown('<div class="qr-container">', unsafe_allow_html=True)
                    # CORREÇÃO APLICADA AQUI ↓
                    st.image(qr_img, use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Links de download
                    st.subheader("📥 Download")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown(
                            get_image_download_link(
                                qr_img, 
                                f"qrcode_cosmico_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                                "⬇️ Baixar PNG"
                            ), 
                            unsafe_allow_html=True
                        )
                    
                    with col2:
                        # Converter para alta resolução
                        high_res_img = qr_img.resize((512, 512), Image.Resampling.LANCZOS)
                        st.markdown(
                            get_image_download_link(
                                high_res_img,
                                f"qrcode_cosmico_hd_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                                "⭐ Baixar HD"
                            ),
                            unsafe_allow_html=True
                        )
                    
                    # Informações técnicas
                    with st.expander("📊 Informações Técnicas"):
                        st.write(f"**Tipo:** {input_type}")
                        st.write(f"**Conteúdo:** `{content}`")
                        st.write(f"**Tamanho:** {len(content)} caracteres")
                        st.write(f"**Data:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
                        
                        st.info("""
                        **💡 Sobre QR Codes:**
                        - Máximo de caracteres: 4.296 (numérico) ou 1.817 (texto)
                        - Não armazena imagens ou áudio diretamente
                        - Ideal para textos curtos, URLs e dados de contato
                        - Suporta: URLs, telefones, e-mails, Wi-Fi, localização
                        """)
                else:
                    st.error("❌ Falha ao gerar o QR Code. Tente novamente.")
                
            except Exception as e:
                st.error(f"❌ Erro ao gerar QR Code: {str(e)}")
        else:
            st.warning("⚠️ Por favor, insira um conteúdo válido para gerar o QR Code.")
    
    # Seção de informações
    with st.container():
        st.markdown("""
        <div class="info-box">
        <h3>🚀 Como usar seu QR Code Cósmico:</h3>
        <ul>
        <li><strong>Imprima</strong> e cole em cartões de visita</li>
        <li><strong>Compartilhe</strong> digitalmente em redes sociais</li>
        <li><strong>Use</strong> em materiais promocionais</li>
        <li><strong>Cole</strong> em produtos ou embalagens</li>
        <li><strong>Adicione</strong> em apresentações e documentos</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
if __name__ == "__main__":
    main()
