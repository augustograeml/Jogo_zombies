//codigo reaproveitado de https://www.youtube.com/watch?v=T31MoLJws4U&t=1788s

#include <SFML/Graphics.hpp>
#include <iostream>
#include <sstream>

namespace Estados
{
    namespace Menus
    {
        class Textbox
        {
        private:
            bool isSelected = false;
            sf::Text textbox; 
            std::ostringstream text;
            bool hasLimit = false;
            std::size_t limit = 0;


            void inputLogic(int charTyped);
            void deleteLastChar();
        public:
            Textbox(){}
            Textbox(int size, sf::Color color, bool sel);
            ~Textbox() = default;
            void setFont(sf::Font &font) {textbox.setFont(font);}
            void setPosition(sf::Vector2f pos){textbox.setPosition(pos);}
            void setLimit(bool ToF, int lim);
            void setLimit(bool ToF) {hasLimit = ToF;}
            void setSelected(bool sel) ;
            std::string getText() const {return text.str();}
            void drawTo(sf::RenderWindow &window) const {window.draw(textbox);}
            void typedOn(sf::Event input);
        
        };  
    }
}
