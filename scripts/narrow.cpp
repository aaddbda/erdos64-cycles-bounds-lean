// Enumerate graphs with no C4, C8 or C16 in reverse vertex deletion order.
#include <algorithm>
#include <iostream>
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
    return sig+32*min(u,v)+max(u,v);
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
    for(int i=0;i<n-1;i++)if(signature(i)==k && colors[i]<colors[n-1])return false;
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
// Complete the cubic vertices of minimal examples for 7 to 20 high vertices.
using W=uint64_t;
int order;
inline W mask(int i){return W(1)<<i;}
inline int pick(W &s){int i=__builtin_ctzll(s);s&=s-1;return i;}
W adj[80],stub[80],need,highmask=0;
int residual[80],firsts[80];
uint64_t tried,states,visits[80],maxStates;int shard,parts;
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
W compatible[80],ends2,ends1;
void finish(int depth,int next){
    if(maxStates && states>=maxStates){cout<<"STOP "<<tried<<" "<<states<<endl;exit(3);}
    states++;visits[depth]++;
    if(!need){
        cout<<"CHECK GRAPH "<<tried<<endl;
        
        cout<<endl;exit(2);
    }
    W tmp=need;
    int x=next<0?pick(tmp):next;
    if(next<0){
        int best=-1;
        tmp=need;
        while(tmp){
            int i=pick(tmp);
            if(residual[i]!=1)continue;
            W a=stub[i];
            int score=0;
            while(a)score+=deg[pick(a)];
            score=score+16*(64-__builtin_popcountll(compatible[i]&need));
            if(score>best){best=score;x=i;}
        }
    }
    W avail=need&~adj[x]&~mask(x);

    if(!avail)return;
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
        if((ends1&mask(y)) && residual[y]==2 && !(compatible[x]&need&~(mask(y)|mask(x))))continue;
        if(--residual[x]==0)need^=mask(x);
        if(--residual[y]==0)need^=mask(y);
        add(x,y);
        if(residual[x]||residual[y]||completeLow(x))finish(depth+1,residual[x]?x:residual[y]?y:-1);
        cut(x,y);
        ++residual[x];++residual[y];
        need=saved;
    }
}
int raised[32];
void build(){
    if((tried++%parts)!=(uint64_t)shard)return;
    for(int i=0;i<order;i++){adj[i]=0;firsts[i]=-1;}
    int next=nmax;
    for(int i=0;i<nmax;i++)for(int j=0;j<i;j++)if(g[i]&bit(j)){
        add(i,next);add(j,next++);
    }

    ends2=mask(next)-mask(nmax);
    for(int i=0;i<nmax;i++){
        int begin=next;
        for(int k=__builtin_popcount(g[i]);k<4+raised[i];k++){
            if(next>begin)firsts[next]=next-1;
            add(i,next++);
        }
    }
    ends1=(mask(next)-mask(nmax))^ends2;
    assert(next<=order);
    for(int i=next+1;i<order;i++)firsts[i]=i-1;
    need=mask(order)-mask(nmax);
    for(int i=nmax;i<order;i++){
        stub[i]=adj[i];residual[i]=3-__builtin_popcountll(stub[i]);
    }
    for(int i=nmax;i<order;i++){
        W bad=mask(i);
        forbid<2>(i,mask(i),bad);
        forbid<6>(i,mask(i),bad);
        forbid<14>(i,mask(i),bad);
        compatible[i]=need&~bad;
    }
    if(maxStates!=1)finish(0,-1);
}
int extra;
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
    if(mx>extra-deficiency)return;
    for(int total=extra%2;total<=extra-deficiency;total+=2)distribute(0,total);
}
void search(int n,int k){
    unsigned ex=0;for(int i=0;i<n;i++)if(deg[i]>4)ex+=deg[i]-4;
    if(ex>unsigned(extra-k)|| (n && !keep(n)))return;
    ++countBy[n][k];
    if(n==nmax){consider(k);return;}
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
int main(int argc,char**argv){
    assert(argc==6);
    nmax=atoi(argv[1]);extra=atoi(argv[2]);cap=extra-extra%2;
    assert(nmax>=7&&nmax<=20&&(extra==10||extra==11));
    highmask=mask(nmax)-1;order=3*nmax+extra;
    assert(order>=32&&order<64);
    maxStates=atoll(argv[3]);shard=atoi(argv[4]);parts=atoi(argv[5]);
    search(0,0);
    cout<<"DONE "<<shard<<" "<<tried<<" "<<states<<endl;
    for(int i=0;i<order;i++)cout<<visits[i]<<" ";
    cout<<endl;
}