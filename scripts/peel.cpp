// Search all reversed degeneracy orders with a prescribed deficiency bound.
#include <iostream>
#include <cstdint>
#include <cstdlib>
#include <cassert>
using namespace std;
using U=unsigned;
U g[32];
uint64_t countBy[32][32];
int cap,nmax;
// A minimum-degree vertex with lexicographically least sorted neighbour degrees
// can always be the last vertex of a reversed deletion order.
int signature(int x){
    int degree=__builtin_popcount(g[x]),lo=32,hi=0;
    if(degree>2)return 100000;
    U s=g[x];
    while(s){
        int y=__builtin_ctz(s);s&=s-1;
        int k=__builtin_popcount(g[y]);
        if(k<lo)lo=k;
        if(k>hi)hi=k;
    }
    return 4096*degree+64*lo+hi;
}
bool keep(int x){
    int key=signature(x);
    for(int i=0;i<x;i++)if(signature(i)<key)return false;
    return true;
}
inline U bit(int i){return U(1)<<i;}
int pop(U &s){int x=__builtin_ctz(s);s&=s-1;return x;}
template<int h> void ends(int i,U path,U &bad){
    U s=g[i]&~path;
    if constexpr(h==1)bad|=s;
    else while(s){
        int j=pop(s);
        ends<h-1>(j,path|bit(j),bad);
    }
}
void search(int n,int k){
    if(n && !keep(n-1))return;
    ++countBy[n][k];
    if(n==nmax)return;
    if(k+2<=cap)search(n+1,k+2);
    for(int i=0;i<n;i++){
        U bad=0;
        ends<2>(i,bit(i),bad);
        if(n>=7)ends<6>(i,bit(i),bad);
        g[i]|=bit(n);g[n]=bit(i);
        if(k+1<=cap)search(n+1,k+1);
        for(int j=0;j<i;j++)if(!(bad&bit(j))){
            g[j]|=bit(n);g[n]|=bit(j);
            search(n+1,k);
            g[j]^=bit(n);g[n]^=bit(j);
        }
        g[i]^=bit(n);g[n]=0;
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    nmax=atoi(argv[1]);cap=atoi(argv[2]);
    assert(nmax>=1&&nmax<=25&&cap>=2&&cap<30);
    search(0,0);
    for(int n=1;n<=nmax;n++){
        cout<<n;
        for(int i=2;i<=cap;i++)cout<<" "<<countBy[n][i];
        cout<<"\n";
    }
}
