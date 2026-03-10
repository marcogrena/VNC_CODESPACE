#include <SDL/SDL.h>
#include <iostream>

int main(int argc, char* argv[]) {
    if (SDL_Init(SDL_INIT_VIDEO) < 0) {
        std::cerr << "Impossibile inizializzare SDL: " << SDL_GetError() << std::endl;
        return 1;
    }

    SDL_Surface* screen = SDL_SetVideoMode(640, 480, 32, SDL_SWSURFACE);
    if (!screen) {
        std::cerr << "Impossibile creare la finestra: " << SDL_GetError() << std::endl;
        SDL_Quit();
        return 1;
    }

    SDL_WM_SetCaption("Finestra SDL", nullptr);

    // Attendi 3 secondi
    SDL_Delay(3000);

    SDL_Quit();
    return 0;
}
