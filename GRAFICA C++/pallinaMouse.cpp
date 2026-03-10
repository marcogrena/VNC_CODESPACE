#include "simple_graphics.h"
#include <vector>
#include <cstdlib>
#include <ctime>
#include <cmath>

struct Ball {
    int x, y, r;
    int dx, dy;
    int red, green, blue;
    int dr, dg, db;
};

bool isInside(int px, int py, const Ball& b) {
    int dx = px - b.x;
    int dy = py - b.y;
    return dx*dx + dy*dy <= b.r * b.r;
}

int main() {
    SDL_Surface* screen = initGraphics(400, 300, "Cerchio Rimbalzante");
    std::srand(std::time(nullptr));

    std::vector<Ball> balls = {
        {200, 150, 30, 3, 2, 128, 64, 200, 2, 3, 4}
    };

    bool running = true;
    while (running) {
        SDL_Event event;
        if (SDL_PollEvent(&event)) {
            if (event.type == SDL_KEYDOWN || event.type == SDL_QUIT)
                running = false;
            if (event.type == SDL_MOUSEBUTTONDOWN && event.button.button == SDL_BUTTON_LEFT) {
                int mx = event.button.x, my = event.button.y;
                std::vector<Ball> newBalls;
                for (auto& b : balls) {
                    if (isInside(mx, my, b)) {
                        // Dividi la pallina in due
                        Ball b1 = b;
                        Ball b2 = b;
                        // Cambia direzione e colore
                        b1.dx = -b.dx;
                        b1.dy = b.dy;
                        b2.dx = b.dx;
                        b2.dy = -b.dy;
                        b1.red = (b.red + 50) % 256;
                        b2.blue = (b.blue + 100) % 256;
                        newBalls.push_back(b1);
                        newBalls.push_back(b2);
                    } else {
                        newBalls.push_back(b);
                    }
                }
                balls = newBalls;
            }
        }

        SDL_LockSurface(screen);
        fill(screen, SDL_MapRGB(screen->format, 0, 0, 0)); // Sfondo nero

        for (auto& b : balls) {
            // Aggiorna colore
            b.red   = (b.red + b.dr) % 256;
            b.green = (b.green + b.dg) % 256;
            b.blue  = (b.blue + b.db) % 256;
            Uint32 colore = SDL_MapRGB(screen->format, b.red, b.green, b.blue);

            // Disegna il cerchio
            drawCircle(screen, b.x, b.y, b.r, colore);

            // Muovi il cerchio
            b.x += b.dx;
            b.y += b.dy;

            // Rimbalzo sui bordi
            if (b.x - b.r < 0 || b.x + b.r >= screen->w)  b.dx = -b.dx;
            if (b.y - b.r < 0 || b.y + b.r >= screen->h)  b.dy = -b.dy;
        }

        SDL_UnlockSurface(screen);
        refresh(screen);

        delay(20);
    }

    SDL_Quit();
    return 0;
}