#include "../Interface/controles.h"
#include "../Interface/tema.h"
#include "../Interface/preferencias.h"
#include "../Persistencia/arquivo.h"
#include <set>
namespace Interface {
void ConfiguracaoControles::validar() const {
    std::set<int> usadas;
    for(const auto& jogador:teclas)for(int t:jogador)
        if(t<0 || t>=sf::Keyboard::KeyCount || t==sf::Keyboard::Escape || !usadas.insert(t).second)
            throw std::runtime_error("Tecla reservada ou ja usada por outra acao.");
    for(int t:interagir)if(t<0 || t>=sf::Keyboard::KeyCount || t==sf::Keyboard::Escape || !usadas.insert(t).second)throw std::runtime_error("Tecla de interacao em conflito.");
    if(dispositivos[0]==dispositivos[1])throw std::runtime_error("Escolha um dispositivo diferente para cada jogador.");
    for(auto d:dispositivos)if(d>=sf::Joystick::Count)throw std::runtime_error("Dispositivo invalido.");
    for(unsigned n=0;n<2;++n)if(botoes_interagir[n]>=sf::Joystick::ButtonCount || botoes_interagir[n]==botoes[n])throw std::runtime_error("Botoes de pulo e interacao devem ser diferentes.");
    for(auto b:botoes)if(b>=sf::Joystick::ButtonCount)throw std::runtime_error("Botao invalido.");
}
ConfiguracaoControles ConfiguracaoControles::carregar() {
    ConfiguracaoControles c;
    if(std::filesystem::exists("controles.json")) {
        auto j=Persistencia::ler_json("controles.json");
        c.teclas=j.at("teclas").get<decltype(c.teclas)>();c.botoes=j.at("botoes").get<decltype(c.botoes)>();
        c.personalizado=j.at("personalizado").get<decltype(c.personalizado)>();
        if(j.contains("dispositivos"))c.dispositivos=j.at("dispositivos").get<decltype(c.dispositivos)>();
        if(j.contains("interagir"))c.interagir=j.at("interagir").get<decltype(c.interagir)>();
        else {
            // Mapeamentos antigos podem ocupar as novas teclas de interacao.
            std::set<int> ocupadas;
            for(const auto& jogador:c.teclas)ocupadas.insert(jogador.begin(),jogador.end());
            for(auto& tecla:c.interagir) {
                if(ocupadas.count(tecla)) {
                    for(int candidata=0;candidata<sf::Keyboard::KeyCount;++candidata)
                        if(candidata!=sf::Keyboard::Escape && !ocupadas.count(candidata)) {tecla=candidata;break;}
                }
                ocupadas.insert(tecla);
            }
        }
        if(j.contains("botoes_interagir"))c.botoes_interagir=j.at("botoes_interagir").get<decltype(c.botoes_interagir)>();
        else for(unsigned n=0;n<2;++n)if(c.botoes[n]==c.botoes_interagir[n])c.botoes_interagir[n]=0;
        c.validar();
    }
    return c;
}
ConfiguracaoControles& ConfiguracaoControles::instancia() {
    static ConfiguracaoControles c=[] {try{return carregar();}catch(const std::exception&){return ConfiguracaoControles{};}}();return c;
}
void ConfiguracaoControles::salvar() const {
    validar();Persistencia::escrever_json("controles.json",{{"teclas",teclas},{"botoes",botoes},{"personalizado",personalizado},{"interagir",interagir},{"dispositivos",dispositivos},{"botoes_interagir",botoes_interagir}});
}
void ConfiguracaoControles::atribuir(unsigned jogador,unsigned acao,int tecla) {
    auto copia=*this;copia.teclas.at(jogador).at(acao)=tecla;copia.personalizado.at(jogador)=true;
    copia.validar();copia.salvar();*this=copia;
}
Logica::Controle combinar_controle(Logica::Controle c,float x,float y,bool pulo) {
    c.esquerda|=x<-25;c.direita|=x>25;c.descer|=y>25;c.pular|=pulo;return c;
}
Logica::Comandos ler_controles(bool solo) {
    using K=sf::Keyboard;Logica::Comandos comandos{};
    const auto& c=ConfiguracaoControles::instancia();sf::Joystick::update();
    for(unsigned j=0;j<(solo?1u:2u);++j) {
        const auto& t=c.teclas[j];
        auto pressionada=[&](int i){return K::isKeyPressed(static_cast<K::Key>(t[i]));};
        auto& a=comandos[j];a={pressionada(0),pressionada(1),pressionada(2),pressionada(3)};
        a.interagir=K::isKeyPressed(static_cast<K::Key>(c.interagir[j]));
        if(solo && !c.personalizado[0]) {
            a.esquerda|=K::isKeyPressed(K::Left);a.direita|=K::isKeyPressed(K::Right);
            a.pular|=K::isKeyPressed(K::Up)||K::isKeyPressed(K::Space);a.descer|=K::isKeyPressed(K::Down);
        }
        const auto dispositivo=c.dispositivos[j];
        if(sf::Joystick::isConnected(dispositivo)) {
            a.interagir|=sf::Joystick::isButtonPressed(dispositivo,c.botoes_interagir[j]);
            auto eixo=[&](sf::Joystick::Axis analogico,sf::Joystick::Axis digital) {
                float v=sf::Joystick::hasAxis(dispositivo,analogico)?sf::Joystick::getAxisPosition(dispositivo,analogico):0;
                if(sf::Joystick::hasAxis(dispositivo,digital)) {float d=sf::Joystick::getAxisPosition(dispositivo,digital);if(std::abs(d)>25)v=d;}
                return v;
            };
            // POV vertical do SFML aponta positivo para cima.
            const float y=sf::Joystick::hasAxis(dispositivo,sf::Joystick::Y)?sf::Joystick::getAxisPosition(dispositivo,sf::Joystick::Y):0;
            a=combinar_controle(a,eixo(sf::Joystick::X,sf::Joystick::PovX),y,
                sf::Joystick::isButtonPressed(dispositivo,c.botoes[j]));
        }
    }
    return comandos;
}
namespace {
std::string nome_tecla(int t) {
    using K=sf::Keyboard;
    if(t>=K::A && t<=K::Z)return std::string(1,'A'+t-K::A);
    if(t>=K::Num0 && t<=K::Num9)return std::string(1,'0'+t-K::Num0);
    if(t>=K::Numpad0 && t<=K::Numpad9)return "Numerico "+std::to_string(t-K::Numpad0);
    if(t>=K::F1 && t<=K::F15)return "F"+std::to_string(t-K::F1+1);
    switch(t) {case K::Left:return "Esquerda";case K::Right:return "Direita";case K::Up:return "Cima";
    case K::Down:return "Baixo";case K::Space:return "Espaco";case K::Enter:return "Enter";
    case K::LShift:return "Shift esquerdo";case K::RShift:return "Shift direito";
    case K::LControl:return "Ctrl esquerdo";case K::RControl:return "Ctrl direito";case K::Tab:return "Tab";
    case K::LAlt:return "Alt esquerdo";case K::RAlt:return "Alt direito";case K::LSystem:return "Super esquerdo";case K::RSystem:return "Super direito";
    case K::Menu:return "Menu";case K::LBracket:return "[";case K::RBracket:return "]";case K::Semicolon:return ";";case K::Comma:return ",";case K::Period:return ".";
    case K::Apostrophe:return "Apostrofo";case K::Slash:return "Barra";case K::Backslash:return "Barra invertida";case K::Grave:return "Acento grave";
    case K::Equal:return "=";case K::Hyphen:return "Hifen";case K::Backspace:return "Apagar";case K::PageUp:return "Page Up";case K::PageDown:return "Page Down";
    case K::Home:return "Home";case K::End:return "End";case K::Insert:return "Insert";case K::Delete:return "Delete";
    case K::Add:return "Somar";case K::Subtract:return "Subtrair";case K::Multiply:return "Multiplicar";case K::Divide:return "Dividir";case K::Pause:return "Pause";
    default:return "Desconhecida";}
}
}
bool MenuControles::tratar(const sf::Event& e) {
    auto& c=ConfiguracaoControles::instancia();
    try {
        if(aguardando) {
            if(e.type==sf::Event::JoystickButtonPressed && e.joystickButton.button==7){aguardando=false;return true;}
            if(e.type==sf::Event::KeyPressed && e.key.code==sf::Keyboard::Escape){aguardando=false;return true;}
            if(opcao<8 && e.type==sf::Event::KeyPressed) {c.atribuir(opcao/4,opcao%4,e.key.code);aguardando=false;mensagem="Tecla salva.";}
            if(opcao>=8 && opcao<10 && e.type==sf::Event::KeyPressed) {
                auto copia=c;copia.interagir[opcao-8]=e.key.code;copia.salvar();c=copia;aguardando=false;mensagem="Interacao salva.";
            }
            if(opcao>=10 && opcao<14 && e.type==sf::Event::JoystickButtonPressed) {
                unsigned jogador=(opcao-10)%2;
                if(e.joystickButton.joystickId==c.dispositivos[jogador]) {
                    auto copia=c;(opcao<12?copia.botoes:copia.botoes_interagir)[jogador]=e.joystickButton.button;
                    copia.salvar();c=copia;aguardando=false;mensagem="Botao salvo.";
                }
            }
            return true;
        }
        if(e.type!=sf::Event::KeyPressed)return true;
        if(e.key.code==sf::Keyboard::Escape)return false;
        if(e.key.code==sf::Keyboard::Up)opcao=(opcao+16)%17;
        if(e.key.code==sf::Keyboard::Down)opcao=(opcao+1)%17;
        if(e.key.code==sf::Keyboard::Enter) {
            if(opcao==16){ConfiguracaoControles novo;novo.salvar();c=novo;mensagem="Padrao restaurado.";}
            else if(opcao>=14) {
                auto copia=c;const unsigned jogador=opcao-14;
                do{copia.dispositivos[jogador]=(copia.dispositivos[jogador]+1)%sf::Joystick::Count;}while(copia.dispositivos[jogador]==copia.dispositivos[1-jogador]);
                copia.salvar();c=copia;mensagem="Dispositivo selecionado.";
            }
            else {aguardando=true;mensagem=opcao<10?"Pressione a nova tecla (Esc cancela).":"Pressione o botao de pulo no controle indicado.";}
        }
    }catch(const std::exception& erro){mensagem=erro.what();}
    return true;
}
void MenuControles::desenhar(sf::RenderWindow& janela) const {
    Tema::titulo(janela,"CONTROLES",80,64);
    const auto& c=ConfiguracaoControles::instancia();const char* a[]={"Esquerda","Direita","Pular","Descer"};
    for(unsigned i=0;i<17;++i) {
        std::string linha;
        if(i<8)linha="J"+std::to_string(i/4+1)+" / "+a[i%4]+": "+nome_tecla(c.teclas[i/4][i%4]);
        else if(i<10)linha="J"+std::to_string(i-7)+" / Interagir: "+nome_tecla(c.interagir[i-8]);
        else if(i<14)linha="J"+std::to_string((i-10)%2+1)+(i<12?" / Pulo: botao ":" / Interagir: botao ")+std::to_string((i<12?c.botoes:c.botoes_interagir)[(i-10)%2]+1);
        else if(i<16)linha="J"+std::to_string(i-13)+" / Dispositivo "+std::to_string(c.dispositivos[i-14]+1)+(sf::Joystick::isConnected(c.dispositivos[i-14])?" conectado":" desconectado");
        else linha="Restaurar padrao";
        Tema::botao(janela,{85,155+33.f*i,854,30},linha,opcao==i,17);
    }
    auto escrever=[&](std::string t,float y) {sf::Text texto(t,fonte_interface(),19);texto.setPosition(90,y);aplicar_texto(texto,840);janela.draw(texto);};
    escrever(aguardando?mensagem:"Setas: escolher | Enter: alterar | Esc: voltar",755);
    if(!aguardando)escrever(mensagem,788);
    escrever("Padrao solo: WASD + setas + espaco. Remapear J1 remove os atalhos extras.",825);
    escrever("Controles 1/2: analogico ou direcional horizontal; analogico para descer.",860);
}
}
