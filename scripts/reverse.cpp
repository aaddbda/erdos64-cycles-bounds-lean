// Enumerate graphs with no C4, C8 or C16 in reverse vertex deletion order.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <unordered_set>
using namespace std;
using U=uint32_t;
using S=uint64_t;
constexpr int N=26;
U g[N];
int deg[N],cap,nmax;
S countBy[N][32];
U bit(int i){return U(1)<<i;}
int pop(U &s){int x=__builtin_ctz(s);s&=s-1;return x;}
template<int h> void ends(int i,U path,U &bad){
    U s=g[i]&~path;
    if constexpr(h==1)bad|=s;
    else while(s){
        int j=pop(s);
        ends<h-1>(j,path|bit(j),bad);
    }
}
struct Hash {
    size_t operator()(const array<U,N> &a)const{
        size_t result=1;
        for(U x:a)result=1000003*result+x;
        return result;
    }
};
unordered_set<array<U,N>,Hash> seen[N];
int signature(int i){
    int sig=deg[i]*2048;
    if(deg[i]>2)return sig;
    U e=g[i];int u=0,v=0;
    if(e)u=deg[pop(e)];
    if(e)v=deg[pop(e)];
    return sig+2000-32*max(u,v)-min(u,v);
}
bool keep(int n){
    int k=signature(n-1);
    for(int i=0;i<n-1;i++)if(signature(i)<k)return false;
    int ord[N],colors[N],next[N];
    iota(ord,ord+n,0);
    copy(deg,deg+n,colors);
    for(int round=0;round<5;round++){
        S label[N];
        for(int i=0;i<n;i++){
            U s=g[i];S v=0;
            while(s)v+=S(1)<<(2*colors[pop(s)]);
            label[i]=(S(colors[i])<<58)+v;
        }
        sort(ord,ord+n,[&](int i,int j){
            if(label[i]!=label[j])return label[i]<label[j];
            return i<j;
        });
        int last=0;
        for(int t=0;t<n;t++){
            if(t && label[ord[t-1]]!=label[ord[t]])++last;
            next[ord[t]]=last;
        }
        copy(next,next+n,colors);
        if(last==n-1)break;
    }
    for(int i=0;i<n-1;i++)if(signature(i)==k && colors[i]>colors[n-1])return false;
    // The hash table compares complete relabelled matrices, including all zeroes.
    array<U,N> code{};
    for(int i=0;i<n;i++)next[ord[i]]=i;
    for(int i=0;i<n;i++){
        U s=g[ord[i]],row=0;
        while(s)row|=bit(next[pop(s)]);
        code[i]=row;
    }
    if(seen[n].size()>=500000)seen[n].clear();
    return seen[n].insert(code).second;
}
void search(int n,int k){
    if(n && !keep(n))return;
    ++countBy[n][k];
    if(n==nmax)return;
    if(k+2<=cap)search(n+1,k+2);
    for(int i=0;i<n;i++){
        U bad=0;
        if(i){
            ends<2>(i,bit(i),bad);
            if(n>=7)ends<6>(i,bit(i),bad);
            if(n>=15 && ((bit(i)-1)&~bad))ends<14>(i,bit(i),bad);
        }
        g[i]|=bit(n);g[n]=bit(i);deg[n]=1;++deg[i];
        if(k+1<=cap)search(n+1,k+1);
        deg[n]=2;
        U avail=(bit(i)-1)&~bad;
        while(avail){
            int j=pop(avail);
            g[j]|=bit(n);g[n]|=bit(j);++deg[j];
            search(n+1,k);
            g[j]^=bit(n);g[n]^=bit(j);--deg[j];
        }
        g[i]^=bit(n);g[n]=0;deg[n]=0;--deg[i];
    }
}
int main(int argc,char **argv){
    assert(argc==3);
    nmax=atoi(argv[1]);cap=atoi(argv[2]);
    assert(nmax>=1&&nmax<N&&cap>=2&&cap<30);
    search(0,0);
    for(int n=1;n<=nmax;n++){
        printf("%d",n);
        for(int i=2;i<=cap;i++)printf(" %llu",(unsigned long long)countBy[n][i]);
        puts("");
    }
}
