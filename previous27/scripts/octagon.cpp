// All weak distance ranks at a pin, in cyclic order. Use only necessary
// inequalities from strict triangle inequalities at the crossing of diagonals.
#include <array>
#include <algorithm>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
constexpr int N=8,M=1933;
using Bits=bitset<M>;
using Row=array<int,N>;
vector<Row> rows;
Bits ok[N][M];
uint64_t nodes[N+1]={}, arcs[N]={};
int order[N]={0,1,7,2,6,3,5,4};
int chosen[N]={};
// Two pins 0,b. For targets x,y on the same open arc from 0 toward b,
// with x first, d(0,y)+d(b,x)>d(0,x)+d(b,y).
bool compatible(const Row& a,const Row& c,int b){
    for(int x=1;x<N;x++)for(int y=x+1;y<N;y++){
        if(y<b && a[y]<=a[x] && c[N+x-b]<=c[N+y-b])return false;
        if(x>b && a[x]<=a[y] && c[y-b]<=c[x-b])return false;
    }
    return true;
}
void dfs(int depth,array<Bits,N> dom){
    nodes[depth]++;
    if(depth==N){
        cout<<"leaf";
        for(int i:chosen)cout<<" "<<i;
        cout<<'\n';
        return;
    }
    int i=order[depth];
    for(size_t u=dom[i]._Find_first();u<M;u=dom[i]._Find_next(u)){
        auto nxt=dom;
        bool good=true;
        chosen[i]=int(u);
        for(int h=depth+1;h<N;h++){
            int j=order[h];
            nxt[j]&=ok[(j+N-i)%N][u];
            if(nxt[j].none()){good=false;break;}
        }
        if(good)dfs(depth+1,nxt);
    }
}
int main(){
    for(int code=0;code<2187;code++){
        Row a{};int mask=0,k=code;
        for(int i=1;i<N;i++,k/=3){a[i]=k%3;mask|=1<<a[i];}
        if(mask==1||mask==3||mask==7)rows.push_back(a);
    }
    if(rows.size()!=M){cerr<<rows.size()<<endl;return 2;}
    for(int b=1;b<N;b++){
        for(int i=0;i<M;i++)for(int j=0;j<M;j++){
            if(compatible(rows[i],rows[j],b)){
                ok[b][i].set(j);arcs[b]++;
            }
        }
    }
    array<Bits,N> dom;
    for(auto &x:dom)x.set();
    dfs(0,dom);
    cout<<"domains "<<rows.size()<<"\ncompat";
    for(int i=1;i<N;i++)cout<<" "<<arcs[i];
    cout<<"\nnodes";
    for(auto x:nodes)cout<<" "<<x;
    cout<<endl;
}
