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
// Complete the cubic vertices of minimal examples for 8 to 15 high vertices.
using W=uint64_t;
int order;
inline W mask(int i){return W(1)<<i;}
inline int pick(W &s){int i=__builtin_ctzll(s);s&=s-1;return i;}
W adj[64],stub[64],need,highmask=0;
int deg[64],firsts[64];
uint64_t tried,states,visits[64];
void add(int x,int y){adj[x]|=mask(y);adj[y]|=mask(x);}
void cut(int x,int y){adj[x]^=mask(y);adj[y]^=mask(x);}
template<int h> void forbid(int v,W used,W &bad){
    W left=adj[v]&~used;
    if constexpr(h==1)bad|=left;
    else while(left){
        int u=pick(left);
        forbid<h-1>(u,used|mask(u),bad);
    }
}
bool completeLow(int x){
    W seen=mask(x),todo=seen,owners=0;
    while(todo){
        int v=pick(todo);
        if(need&mask(v))return true;
        if(owners&stub[v])return true;
        owners|=stub[v];
        W fresh=adj[v]&~highmask&~seen;
        seen|=fresh;todo|=fresh;
    }
    return false;
}
void finish(int depth,int next){
    states++;visits[depth]++;
    if(!need){
        cout<<"CHECK GRAPH "<<tried<<endl;
        for(int i=0;i<order;i++)cout<<adj[i]<<" ";
        cout<<endl;exit(2);
    }
    int x=next<0?__builtin_ctzll(need):next;
    W avail=need&~adj[x]&~mask(x);
    W bad=0;
    forbid<3>(x,mask(x),bad);
    forbid<7>(x,mask(x),bad);
    avail&=~bad;
    if(!avail)return;
    if(depth){
        forbid<15>(x,mask(x),bad);
        avail&=~bad;
    }
    W saved=need;
    while(avail){
        int y=pick(avail);
        if(firsts[y]>=0 && firsts[y]!=x && (adj[firsts[y]]&~highmask)==0)continue;
        if(--deg[x]==0)need^=mask(x);
        if(--deg[y]==0)need^=mask(y);
        add(x,y);
        if(deg[x]||deg[y]||completeLow(x))finish(depth+1,deg[x]?x:deg[y]?y:-1);
        cut(x,y);
        ++deg[x];++deg[y];
        need=saved;
    }
}
int raised[32];
void build(){
    ++tried;
    for(int i=0;i<order;i++){adj[i]=0;firsts[i]=-1;}
    int next=nmax;
    for(int i=0;i<nmax;i++)for(int j=0;j<i;j++)if(g[i]&bit(j)){
        add(i,next);add(j,next++);
    }

    for(int i=0;i<nmax;i++){
        int begin=next;
        for(int k=__builtin_popcount(g[i]);k<4+raised[i];k++){
            if(next>begin)firsts[next]=next-1;
            add(i,next++);
        }
    }
    assert(next<=order);
    for(int i=next+1;i<order;i++)firsts[i]=i-1;
    need=mask(order)-mask(nmax);
    for(int i=nmax;i<order;i++){
        stub[i]=adj[i];deg[i]=3-__builtin_popcountll(stub[i]);
    }
    finish(0,-1);
}
#include <set>
#include <vector>
#include <algorithm>
#include <numeric>
set<vector<int>> seenKeys;
int extra;
bool duplicate(){
    vector<int> ord(nmax),c(nmax);
    iota(ord.begin(),ord.end(),0);
    for(int i:ord)c[i]=__builtin_popcount(g[i]);
    for(int round=0;round<5;round++){
        vector<uint64_t> k(nmax);
        for(int i:ord){
            U z=g[i];
            k[i]=uint64_t(c[i])<<56;
            while(z)k[i]+=uint64_t(1)<<(3*c[pop(z)]);
        }
        sort(ord.begin(),ord.end(),[&](int i,int j){
            return k[i]<k[j]||(k[i]==k[j]&&i<j);
        });
        int h=0;
        for(int i=0;i<nmax;i++){
            if(i && k[ord[i-1]]<k[ord[i]])h++;
            c[ord[i]]=h;
        }
    }
    vector<int> key;
    for(int i:ord){
        int row=0;
        for(int j:ord)row=2*row+int(bool(g[i]&bit(j)));
        key.push_back(row);
    }
    return !seenKeys.insert(key).second;
}
void distribute(int i,int remaining){
    if(i==nmax){
        if(remaining==0)build();
        return;
    }
    int lo=max(0,__builtin_popcount(g[i])-4);
    for(int addend=lo;addend<=remaining;addend++){
        raised[i]=addend;
        distribute(i+1,remaining-addend);
    }
}
void consider(int deficiency){
    int mx=0;
    for(int i=0;i<nmax;i++)mx+=max(0,__builtin_popcount(g[i])-4);
    if(mx>extra-deficiency||duplicate())return;
    for(int total=extra%2;total<=extra-deficiency;total+=2)distribute(0,total);
}
void search(int n,int k){
    if(n && !keep(n-1))return;
    ++countBy[n][k];
    if(n==nmax){consider(k);return;}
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
    assert(argc==3);extra=atoi(argv[2]);assert(extra>0&&extra<=9);
    nmax=atoi(argv[1]);assert(nmax>=8&&nmax<=15);cap=extra-extra%2;
    highmask=mask(nmax)-1;order=3*nmax+extra;
    assert(order>=32);
    search(0,0);
    cout<<"DONE "<<0<<" "<<tried<<" "<<states<<" "<<seenKeys.size()<<endl;
    for(int i=0;i<order;i++)cout<<visits[i]<<" ";
    cout<<endl;
}

