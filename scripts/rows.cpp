// Row expansion of a canonical maximum-degree rooted graph.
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
int parent[64],n,d,a,seedEnd;
Count nodes[64],total,leaves,limits;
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
    for(int j=i-1;j>d&&parent[j]==parent[i];j--){
        U diff=(g[j]^g[i])&~(bit(j)|bit(i));
        if(diff && !(g[j]&bit(first(diff))))return false;
    }
    return true;
}
// Lexicographic maximization against the partial graph, whose unbuilt edges are zero.
// The first cell contains the next possible labels. Each earlier adjacency row
// splits the cells in two, neighbours before non-neighbours.
U parts[64][64];
bool improves(int v,int cnt,int stop){
    if(v>=stop)return false;
    U candidates=parts[v][0];
    while(candidates){
        int x=pop(candidates);
        U mask=0;
        int nc=0,pos=v+1;
        U *dest=parts[v+1];
        for(int j=0;j<cnt;j++){
            U set=parts[v][j]&~bit(x);
            U near=set&g[x],far=set^near;
            if(near){dest[nc++]=near;mask|=low(sizeOf(near))<<pos;}
            if(far)dest[nc++]=far;
            pos+=sizeOf(set);
        }
        U diff=(g[v]^mask)&~low(v+1);
        if(diff){
            if(mask&bit(first(diff)))return true;
        }else if(improves(v+1,nc,stop))return true;
    }
    return false;
}
bool skipNonCanonical(int i){
    if(i==seedEnd||i==seedEnd+3||i==seedEnd+5){
        parts[0][0]=bit(0);parts[0][1]=low(n)^1;
        return improves(0,2,i);
    }
    return false;
}
int shard=0,modulo=1;
Count splitCounter=0;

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
        if(!a && (d==3 || (d==4 && (highs&bit(i)))))keep&=~g[x];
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
    ++nodes[i];++total;
    if(limits && total>=limits){
        printf("STOP %llu %.3f\n",(unsigned long long)total,now());
        for(int j=0;j<=n;j++)printf(" %llu",(unsigned long long)nodes[j]);
        puts("");exit(3);
    }
    if(i==end){
        if(end<n)return;
        ++leaves;
#ifndef DROP_C16
        for(int s=0;s+16<=n;s++)if(cycle(s,s,16,bit(s)))return;
#endif
        for(int u=0;u<n;u++)printf("%llx ",(unsigned long long)g[u]);
        puts("WITNESS");exit(2);
    }
    if(skipNonCanonical(i))return;
    if(i==seedEnd+2 && modulo>1 && (splitCounter++%modulo)!=(Count)shard)return;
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
    // For a triangle-free root neighbourhood, no maximum-degree vertex
    // can belong to a triangle. Only degrees three and four use this test.
    if(!a && d==3){
        U h=g[i];
        while(h)free&=~g[pop(h)];
    }
    if(base<=3)fillrow(i,end,3-base,free);
    if(upper>3){
        if(!a && d==4){
            U h=g[i];
            while(h){
                U near=g[pop(h)];
                if(near&g[i])return;
                free&=~near;
            }
        }
        highs|=bit(i);
        for(int k=max(4,base);k<=upper;k++)fillrow(i,end,k-base,free&light);
        highs^=bit(i);
    }
}
int main(int argc,char**argv){
    if(argc<4)return 1;
    n=atoi(argv[1]);d=atoi(argv[2]);a=atoi(argv[3]);limits=argc>4?atoll(argv[4]):0;
    assert(1+3*d-2*a<=n&&2*a<=d&&d>=3&&n<60);
    int pos=d+1;
    for(int i=1;i<=d;i++){
        edge(0,i);
        if(i<=2*a && i%2)edge(i,i+1);
        for(int j=0;j<(i<=2*a?1:2);j++){
            edge(i,pos);parent[pos++]=i;
        }
    }
    if(argc>6){shard=atoi(argv[5]);modulo=atoi(argv[6]);}
    seedEnd=pos;
    if(d>3)highs=1;
    rec(d+1,pos);
    printf("%d %d %d %llu %llu %.4f\n",n,d,a,(unsigned long long)total,
           (unsigned long long)leaves,now());
}
