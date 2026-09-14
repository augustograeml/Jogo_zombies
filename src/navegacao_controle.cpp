#include "../Interface/controles.h"
namespace Interface {
std::optional<sf::Event> evento_menu(const sf::Event& e) {
    sf::Event destino{};destino.type=sf::Event::KeyPressed;
    if(e.type==sf::Event::JoystickButtonPressed) {
        const sf::Keyboard::Key teclas[]={sf::Keyboard::Enter,sf::Keyboard::Escape,sf::Keyboard::C,sf::Keyboard::F,sf::Keyboard::P,sf::Keyboard::R,sf::Keyboard::F2,sf::Keyboard::Escape};
        if(e.joystickButton.button>=8)return {};destino.key.code=teclas[e.joystickButton.button];return destino;
    }
    if(e.type==sf::Event::JoystickMoved) {
        static std::array<std::array<int,sf::Joystick::AxisCount>,sf::Joystick::Count> anteriores{};
        auto m=e.joystickMove;if(m.joystickId>=sf::Joystick::Count)return {};
        bool horizontal=m.axis==sf::Joystick::X || m.axis==sf::Joystick::PovX;
        if(!horizontal && m.axis!=sf::Joystick::Y && m.axis!=sf::Joystick::PovY)return {};
        int sentido=m.position>50?1:m.position<-50?-1:0;
        auto& antes=anteriores[m.joystickId][m.axis];bool mudou=sentido!=antes;antes=sentido;
        if(!mudou || !sentido)return {};
        if(m.axis==sf::Joystick::PovY)sentido=-sentido;
        destino.key.code=horizontal?(sentido>0?sf::Keyboard::Right:sf::Keyboard::Left):(sentido>0?sf::Keyboard::Down:sf::Keyboard::Up);return destino;
    }
    return {};
}
}
