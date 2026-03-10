/*
belotti     ~+   ~-   ~+    6
asperti     -   ~   +   5/
cabrera     +   +   +       9
marcandelli +   +   +       9
martinez    ~   -   +   5/
romagna     ~+  +~  ~       6/
spataro     +   -   ~   5/

assenti troppo furbi : Mangili e Yu -> utilizzare tutti gli strumenti compensativi

*/
#include <iostream>
#include <vector>
#include <string>
using namespace std;
int minRicorsivo(int V[],int n, int i=0){
    if (i==n-1) return V[n-1];
    int altri=minRicorsivo(V,n,i+1);
    if (V[i] < altri)
        return V[i];
    else 
        return altri;
}
struct occorrenza{
    char carattere;
    int volte;
};
bool esiste(char l, vector<occorrenza> V){
    for(int i=0;i<V.size();i++){
        if(V[i].carattere==l)
          return true;
    }
    return false;
}
vector<occorrenza> occorrenze(string testo){
    vector<occorrenza> V;
    for (int i=0; i<testo.length();i++){
        char lettera=tolower(testo[i]);
        int v=1;
        for (int j=i+1;j<testo.length();j++)
            if (tolower(testo[j])==lettera)
                v++;
        occorrenza questa;
        questa.carattere=lettera;
        questa.volte=v;
        if (!esiste(lettera,V)){
            V.push_back(questa);
        }
    }
    for(int i=0;i<V.size()-1;i++)
        for(int j=i+1;j<V.size();j++)
            if (V[i].carattere>V[j].carattere)
                swap(V[i],V[j]);
    return V;
}

int main(){
    int V[5]={-11,8,2,3,-4};
    int n=5;
    //cout<<minRicorsivo(V,n,0);
    vector<occorrenza> Occorrenze = occorrenze("Mamma mia come Sto");
    for(int i=0;i<Occorrenze.size();i++)
        cout<<Occorrenze[i].carattere<<"\t"<<Occorrenze[i].volte<<endl;

}
