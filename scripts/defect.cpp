// Degree-two vertex 0. Every other degree is at least three.
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <cassert>
#include <algorithm>
#include <chrono>
using namespace std;
using U=uint64_t;
using Count=uint64_t;
inline U bit(int i){return U(1)<<i;}
inline U low(int n){return bit(n)-1;}
inline int sizeOf(U v){return __builtin_popcountll(v);}
inline int first(U v){return __builtin_ctzll(v);}
inline int pop(U &v){int x=first(v);v&=v-1;return x;}
U g[64],highs;
int parent[64],n,d;
Count total,leaves,seqNum;
unsigned shard=0,modulo=1;
auto start=chrono::steady_clock::now();
double now(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
void edge(int i,int j){g[i]|=bit(j);g[j]|=bit(i);}
void removeEdge(int i,int j){g[i]^=bit(j);g[j]^=bit(i);}
template<int h> inline void paths(int u,U seen,U &bad){
    U c=g[u]&~seen;
    if constexpr(h==1) bad|=c;
    else while(c){
        int v=pop(c);
        paths<h-1>(v,seen|bit(v),bad);
    }
}
bool cycle(int u,int s,int len,U seen){
    if(len==1)return g[u]&bit(s);
    U c=g[u]&~seen&~low(s+1);
    while(c){
        int v=pop(c);
        if(cycle(v,s,len-1,seen|bit(v)))return true;
    }
    return false;
}
bool lexok(int i){
    // The completed rows of any earlier sibling must win a transposition.
    for(int j=i-1;j>=1&&parent[j]==parent[i];j--){
        U diff=(g[j]^g[i])&~(bit(j)|bit(i));
        if(diff && !(g[j]&bit(first(diff))))return false;
    }
    return true;
}
void rec(int i,int end);
void fillrow(int i,int end,int need,U cand){
    if(need>n-end+sizeOf(cand))return;
    if(need<=n-end){
        for(int x=end;x<end+need;x++){edge(i,x);parent[x]=i;}
        if(lexok(i))rec(i+1,end+need);
        for(int x=end;x<end+need;x++)removeEdge(i,x);
    }
    if(!need)return;
    while(cand){
        int x=pop(cand);
        // With the same neighbours in earlier rows, a smaller column must
        // take precedence. Its absence would allow a strict improvement.
        if(x>i+1 && (g[x]&low(i))==(g[x-1]&low(i)) && !(g[i]&bit(x-1)))continue;
        edge(i,x);
        U keep=cand;
        if(need>1){
            U bad=0;
            // A path of length two or six closes with the two new edges.
            paths<2>(x,bit(x)|bit(i),bad);
            paths<6>(x,bit(x)|bit(i),bad);
            keep&=~bad;
        }
        fillrow(i,end,need-1,keep);
        removeEdge(i,x);
    }
}
void rec(int i,int end){
    ++total;
    if(i==7 && modulo>1 && (seqNum++%modulo)!=shard)return;
    if(i==end){
        if(end<n)return;
        ++leaves;
#ifndef DROP_C16
        for(int s=0;s+16<=n;s++)if(cycle(s,s,16,bit(s)))return;
#endif
        for(int u=0;u<n;u++)printf("%llx ",(unsigned long long)g[u]);
        puts("WITNESS");exit(2);
    }
    int base=sizeOf(g[i]);
    int upper=(g[i]&highs)?3:d;
    if(base>upper)return;
    U cand=low(end)&~low(i+1);
    U free=0,light=0;
    while(cand){
        int x=pop(cand);
        int deg=sizeOf(g[x]);
        if(deg<3)light|=bit(x);
        if(deg<((g[x]&highs)?3:d))free|=bit(x);
    }
    if(!free && base+n-end<3)return;
    U bad=0;
    if(free && (upper>base)){
        paths<3>(i,bit(i),bad);
        paths<7>(i,bit(i),bad);
    }
    free&=~bad;
    if(base<=3)fillrow(i,end,3-base,free);
    if(upper>3){
        highs|=bit(i);
        for(int k=max(4,base);k<=upper;k++)fillrow(i,end,k-base,free&light);
        highs^=bit(i);
    }
}
int main(int argc,char**argv){
    if(argc<2)return 1;
    n=atoi(argv[1]);
    if(argc>3){shard=atoi(argv[2]);modulo=atoi(argv[3]);}
    assert(modulo && shard<modulo);
    assert(n>=4&&n<=31);
    d=n/2;
    if(n<6){printf("%d 0 0 0.0\n",n);return 0;}
    edge(0,1);edge(0,2);
    parent[1]=parent[2]=0;
    rec(1,3);
    printf("%d %llu %llu %.4f\n",n,(unsigned long long)total,
           (unsigned long long)leaves,now());
}
