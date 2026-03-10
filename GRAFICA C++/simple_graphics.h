#ifndef SIMPLE_GRAPHICS_H
#define SIMPLE_GRAPHICS_H

#include <SDL/SDL.h>
#include <cmath>

// Inizializza la finestra grafica
inline SDL_Surface* initGraphics(int width, int height, const char* title) {
    SDL_Init(SDL_INIT_VIDEO);
    SDL_Surface* screen = SDL_SetVideoMode(width, height, 32, SDL_SWSURFACE);
    SDL_WM_SetCaption(title, nullptr);
    return screen;
}

// Imposta un pixel
inline void setPixel(SDL_Surface* surface, int x, int y, Uint32 color) {
    if (x < 0 || x >= surface->w || y < 0 || y >= surface->h) return;
    Uint32* pixels = (Uint32*)surface->pixels;
    pixels[(y * surface->w) + x] = color;
}

// Disegna un cerchio pieno
inline void drawCircle(SDL_Surface* surface, int cx, int cy, int radius, Uint32 color) {
    for (int y = -radius; y <= radius; y++)
        for (int x = -radius; x <= radius; x++)
            if (x*x + y*y <= radius*radius)
                setPixel(surface, cx + x, cy + y, color);
}

// Disegna un rettangolo riempito
inline void drawRectangle(SDL_Surface* surface, int x, int y, int w, int h, Uint32 color) {
    for (int i = x; i < x + w; ++i)
        for (int j = y; j < y + h; ++j)
            setPixel(surface, i, j, color);
}

// Disegna una linea
inline void drawLine(SDL_Surface* surface, int x0, int y0, int x1, int y1, Uint32 color) {
    int dx = abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
    int dy = -abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
    int err = dx + dy, e2;
    while (true) {
        setPixel(surface, x0, y0, color);
        if (x0 == x1 && y0 == y1) break;
        e2 = 2 * err;
        if (e2 >= dy) { err += dy; x0 += sx; }
        if (e2 <= dx) { err += dx; y0 += sy; }
    }
}

// Riempie lo schermo con un colore
inline void fill(SDL_Surface* surface, Uint32 color) {
    SDL_LockSurface(surface);
    for (int y = 0; y < surface->h; ++y)
        for (int x = 0; x < surface->w; ++x)
            setPixel(surface, x, y, color);
    SDL_UnlockSurface(surface);
    SDL_Flip(surface);
}

// Controlla se un tasto è premuto (non blocca)
inline bool isKeyPressed(SDLKey key) {
    SDL_PumpEvents();
    Uint8* state = SDL_GetKeyState(nullptr);
    return state[key];
}

// Attende la pressione di un tasto (blocca)
inline SDLKey keyPressed() {
    SDL_Event event;
    while (true) {
        if (SDL_WaitEvent(&event)) {
            if (event.type == SDL_KEYDOWN)
                return event.key.keysym.sym;
            if (event.type == SDL_QUIT)
                return SDLK_ESCAPE;
        }
    }
}

// Aggiorna la finestra (flip)
inline void refresh(SDL_Surface* surface) {
    SDL_Flip(surface);
}

// Attende un certo numero di millisecondi
inline void delay(Uint32 ms) {
    SDL_Delay(ms);
}

// Attende e restituisce true se viene cliccato il mouse (sinistro)
// Restituisce le coordinate del click tramite i parametri x e y
inline bool mouseClick(int& x, int& y) {
    SDL_Event event;
    while (SDL_PollEvent(&event)) {
        if (event.type == SDL_MOUSEBUTTONDOWN && event.button.button == SDL_BUTTON_LEFT) {
            x = event.button.x;
            y = event.button.y;
            return true;
        }
        if (event.type == SDL_QUIT) {
            x = y = -1;
            return true;
        }
    }
    return false;
}

#endif // SIMPLE_GRAPHICS_H