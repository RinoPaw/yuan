// Read-only account of two pinned E4 trajectories; no simulator entry point.
#define main archived_decode_main
#include "decode.cpp"
#undef main
#include <vector>
#include <iomanip>

static constexpr int CUT=200000, END=1000000;
struct Step3 {
    int t=0, donor=0, recipient=0, fuel=0, pos_d=0,pos_y=0,pos_f=0;
    int fuel_uses=0, fuel_entry=0, fuel_material=0;
    bool compare=false, depends=false;
    double coin=0.,p0=0.,p1=0.;
};
struct Tag {
    int mat=0, entry=0, exit=0, active_since=0, first=0, first_end=0, first_slot=-1, uses=0;
    Step3 support{};
    bool old_first=false;
};
struct Counts {
    I entry=0, first2=0,first3=0,first5=0,dead_p=0,censored_p=0;
    I first3_nbr[5]{}, first3_cmp=0, first3_dep=0, first3_na=0;
    I old_y=0,old_y_cmp=0,old_y_na=0,old_y_dep=0;
    I old_exit_same_spell=0, relays=0, relays_cmp=0, relays_na=0, relays_dep=0;
    I same_fuel=0,both_fresh=0, z_postexit=0;
    I cand_prop=0,cand_acc=0;
};
struct Relay {
    int model,bath;
    array<int,64> id{};
    vector<Tag> all{Tag{}};
    Counts c;
    I downstream_during_first=0;
    vector<bool> uniq_y{false},uniq_z{false};
    static double prob(const Scan& from,const Scan& into){
        return exp(-max(0.,(into.E-from.E)/20.+(into.K-from.K)*log(2.)));
    }
    void identity(const State& x){
        vector<bool> seen(all.size());
        for(int i=0;i<64;++i){
            int t=id[i],z=x.s[i];
            check((t!=0)==(z!=0),"identity occupancy");
            if(t==0)continue;
            check(t>0&&t<int(all.size())&&!seen[t]&&!all[t].exit,"identity duplicated/exited");
            seen[t]=true;
            bool m=mat(z);
            check(m==mat(all[t].mat)&&(m?bool(all[t].active_since)==act(z):(z==9||z==10)),"identity class");
        }
    }
    int unique(const State& x,int i) {
        // Geometry of the proposed reaction's actual receiver. Bonds do not substitute contact.
        int out=-1,count=0;
        for(int d=0;d<4;++d){
            int j=G.nb[i][d];
            if(j>=0&&act(x.s[j])&&contact(x.s[i],x.s[j],d)){out=j;++count;}
        }
        check(count<=4,"neighbor count");
        return count==1?out:-1-count;
    }
    bool qualifying_key(const State& x,Key key) {
        if(tick<=CUT||key.slot!=3||!mat(x.s[key.i])||act(x.s[key.i]))return false;
        int y=id[key.i];
        check(y>0&&y<int(all.size()),"recipient identity");
        return all[y].entry>CUT&&!all[y].first&&unique(x,key.i)>=0;
    }
    void tally(const State& x,const Scan& s,const Move& event,Key key,double coin){
        const State& y=event.y;
        int i=key.i,o=key.o,slot=key.slot,z=x.s[i],t=id[i];
        if(slot==4){
            if(!z){
                check(!id[i],"occupied insertion");
                Tag p;
                p.mat=y.s[i];p.entry=tick;
                all.push_back(p);uniq_y.push_back(false);uniq_z.push_back(false);
                id[i]=int(all.size())-1;
                if(tick>CUT&&mat(p.mat))++c.entry;
            }else{
                check(t>0&&!all[t].exit&&!act(z),"invalid boundary exit");
                // Count old x exiting while a qualifying new y remains in its original A segment.
                for(int j=0;j<64;++j)if(int pos=id[j];pos&&all[pos].old_first&&
                        all[pos].support.donor==t&&all[pos].active_since==all[pos].support.t){
                    ++c.old_exit_same_spell;
                }
                all[t].exit=tick;id[i]=0;
            }
            return;
        }
        if(slot==0){
            int j=G.nb[i][o];check(t>0&&id[j]==0,"transport identity");
            id[j]=t;id[i]=0;return;
        }
        if(slot==1||slot==6)return;
        int target=i, activeId=t,fuel=0,pfuel=-1; bool pos=false;
        if(slot==2){ pos=!act(z); }
        else if(slot==3){
            pfuel=G.nb[i][o];check(pfuel>=0,"missing fuel site");
            fuel=id[pfuel];check(fuel&&all[fuel].mat>=9,"fuel identity");
            pos=z>=1&&z<=4;
        }else if(slot==5){
            int j=G.nb[i][o/4],k=G.nb[i][o%4];check(j>=0&&k>=0,"transfer geometry");
            pos=mat(z);
            if(pos){
                target=k;activeId=t;fuel=id[j];check(!id[k],"occupied transfer");
                id[k]=t;id[i]=fuel;id[j]=0;
            }else{
                target=i;activeId=id[k];fuel=t;check(!id[j],"occupied reverse transfer");
                id[i]=id[k];id[j]=fuel;id[k]=0;
            }
            check(fuel&&all[fuel].mat>=9,"transfer fuel identity");
        }
        check(activeId>0&&mat(all[activeId].mat),"activated identity");
        Tag& p=all[activeId];
        if(pos){
            check(!p.active_since&&act(y.s[target]),"active interval start");
            p.active_since=tick;
            if(!p.first){
                p.first=tick;p.first_slot=slot;
                if(p.entry>CUT){
                    if(slot==2)++c.first2;
                    if(slot==3)++c.first3;
                    if(slot==5)++c.first5;
                    if(slot==3) trace_first(x,s,event,key,coin,activeId,pfuel,fuel);
                }
            }
        }else{
            check(p.active_since>0&&!act(y.s[target]),"active interval stop");
            if(p.active_since==p.first) p.first_end=tick;
            p.active_since=0;
        }
        if(fuel)++all[fuel].uses;
    }
    void trace_first(const State& x,const Scan& s,const Move& event,Key k,double coin,
                     int activeId,int pfuel,int fuel){
        int d=unique(x,k.i);
        if(d<0){ ++c.first3_nbr[-1-d];return;}
        ++c.first3_nbr[1];
        int donor=id[d]; check(donor>0&&donor!=activeId&&all[donor].active_since,"donor");
        Tag& r=all[activeId];
        const Tag& g=all[donor];
        const Tag& f=all[fuel];
        Step3 b;
        b.t=tick;b.donor=donor;b.recipient=activeId;b.fuel=fuel;
        b.pos_d=d;b.pos_y=k.i;b.pos_f=pfuel;
        b.fuel_entry=f.entry;b.fuel_material=f.mat;b.fuel_uses=f.uses;
        b.coin=coin;b.p1=prob(s,event.after);
        check(b.p1==1 && coin<b.p1,"unexpected unique contact probability");
        if(auto off=propose(x,s,model,{2,d,0,0})){
            State expected=x;expected.s[d]-=4;
            check(expected==off->y,"counterfactual topology");
            if(auto e0=propose(off->y,off->after,model,k)){
                b.compare=true; b.p0=prob(off->after,e0->after);
                check(b.p0==exp(-0.4),"unexpected no-active probability");
                b.depends=coin>=b.p0;
            }
        }
        if(b.compare){++c.first3_cmp;c.first3_dep+=b.depends;}else ++c.first3_na;
        if(g.entry<=CUT){
            r.support=b;r.old_first=true;++c.old_y;
            if(b.compare){++c.old_y_cmp;c.old_y_dep+=b.depends;}else ++c.old_y_na;
        }
        if(!g.old_first||g.active_since!=g.support.t)return;
        ++downstream_during_first;
        const Step3& a=g.support;
        const Tag& old=all[a.donor];
        if(!(old.exit>a.t&&old.exit<b.t))return;
        ++c.relays;
        if(a.compare&&b.compare){++c.relays_cmp;c.relays_dep+=int(a.depends&&b.depends);}
        else ++c.relays_na;
        c.same_fuel+=a.fuel==b.fuel;
        c.both_fresh+=a.fuel!=b.fuel&&a.fuel_material==9&&b.fuel_material==9&&a.fuel_uses==0&&b.fuel_uses==0;
        c.z_postexit+=r.entry>old.exit;
        uniq_y[donor]=true;uniq_z[activeId]=true;
        auto data=[&](const char* label,const Step3& w){
            cout<<' '<<label<<'='<<w.t<<','<<w.pos_d<<','<<w.pos_y<<','<<w.pos_f<<','<<w.fuel<<','
                <<w.fuel_entry<<','<<w.fuel_material<<','<<w.fuel_uses<<','<<w.compare<<',';
            if(w.compare)cout<<w.depends<<','<<setprecision(17)<<w.coin<<','<<w.p0;
            else cout<<"NA,"<<setprecision(17)<<w.coin<<",NA";
            cout<<','<<w.p1;
        };
        cout<<lane<<" relay old="<<a.donor<<" y="<<donor<<" z="<<activeId
            <<" x_enter="<<old.entry<<" y_enter="<<g.entry<<" z_enter="<<r.entry<<" x_exit="<<old.exit;
        data("first",a);data("second",b);cout<<'\n';
    }
    void finish(){
        for(int i=1;i<int(all.size());++i) if(all[i].old_first){
            const Tag& p=all[i];const Step3& w=p.support;const Tag& old=all[w.donor];
            cout<<lane<<" upstream y="<<i<<" x="<<w.donor<<" t="<<w.t
                <<" compare="<<w.compare<<" depends="<<(w.compare?to_string(w.depends):"NA")
                <<" coin="<<setprecision(17)<<w.coin<<" p_off=";
            if(w.compare)cout<<w.p0;else cout<<"NA";
            cout<<" x_enter="<<old.entry<<" x_exit="<<old.exit<<" y_enter="<<p.entry
                <<" y_first_end="<<p.first_end<<" xyf="<<w.pos_d<<","<<w.pos_y<<","<<w.pos_f
                <<" fuel="<<w.fuel<<" fuel_enter="<<w.fuel_entry<<" fuel_entry_kind="<<w.fuel_material<<" fuel_prev_changes="<<w.fuel_uses<<'\n';
        }
        cout<<lane<<" downstream_during_first_spell "<<downstream_during_first<<'\n';
        for(const auto& p:all)if(mat(p.mat)&&p.entry>CUT&&!p.first){
            if(p.exit)++c.dead_p;else ++c.censored_p;
        }
        check(c.first2+c.first3+c.first5+c.dead_p+c.censored_p==c.entry,"denominator");
        check(c.first3_cmp+c.first3_na==c.first3_nbr[1]&&c.relays_cmp+c.relays_na==c.relays,"funnel");
        I allN=0;for(auto n:c.first3_nbr)allN+=n;check(allN==c.first3,"contact distribution");
        cout<<lane<<" tally"
            <<" entrants="<<c.entry<<" slot2_first="<<c.first2<<" slot3_first="<<c.first3
            <<" slot5_first="<<c.first5<<" departed_P="<<c.dead_p<<" censored_P="<<c.censored_p;
        for(int j=0;j<=4;++j)cout<<" neighbors"<<j<<'='<<c.first3_nbr[j];
        cout<<" legal_first3_one_neighbor_proposals="<<c.cand_prop<<" accepted="<<c.cand_acc
            <<" first3_comparable="<<c.first3_cmp<<" first3_NA="<<c.first3_na<<" first3_dep="<<c.first3_dep
            <<" first3_old_y="<<c.old_y<<" first3_old_y_cmp="<<c.old_y_cmp<<" first3_old_y_NA="<<c.old_y_na
            <<" first3_old_y_dep="<<c.old_y_dep<<" old_exit_same_spell="<<c.old_exit_same_spell
            <<" relays="<<c.relays<<" comparable="<<c.relays_cmp<<" NA="<<c.relays_na<<" double_dep="<<c.relays_dep
            <<" unique_y="<<count(uniq_y.begin(),uniq_y.end(),true)<<" unique_z="<<count(uniq_z.begin(),uniq_z.end(),true)
            <<" same_fuel="<<c.same_fuel<<" both_fresh_distinct_F="<<c.both_fresh<<" z_enter_postexit="<<c.z_postexit<<'\n';
    }
};

static void trace_lane(int a){
    lane="e4/a"+to_string(a)+"_0";
    U64 seed=2026121625ULL+8*a; int m=a/2,d=a%2;
    Words r(seed);Relay relay{m,d};
    ifstream phys(lane+".physical"),tr(lane+".trace");
    check(phys&&tr,"files");
    State x;auto s=scan(x,m);
    tick=0;snapshot(phys,x,r);relay.identity(x);
    for(tick=1;tick<=END;++tick){
        auto key=r.decode();
        if(auto e=propose(x,s,m,key)){
            const auto delta=sub(e->after.whole,s.whole);
            int work=key.slot==4?-20*delta[0]+(d?24:6)*delta[1]+(d?-12:6)*delta[2]:0;
            double exponent=(e->after.E-s.E-work)/20.0+(e->after.K-s.K)*log(2.);
            double coin=(r.next()>>11)*0x1p-53;
            bool accepted=coin<exp(-max(0.,exponent));
            if(relay.qualifying_key(x,key)){++relay.c.cand_prop;relay.c.cand_acc+=accepted;}
            if(accepted){
                string line,extra;int t,b,i,o,u;
                check(bool(getline(tr,line)),"missing accept");
                istringstream row(line);
                check(bool(row>>t>>b>>i>>o>>u)&&!(row>>extra)&&t==tick&&b==key.slot&&i==key.i&&o==key.o&&u==key.u,"accept tuple");
                relay.tally(x,s,*e,key,coin);
                x=e->y;s=e->after;
                relay.identity(x);
            }
        }
        if(tick%5000==0)snapshot(phys,x,r);
    }
    string extra;check(!getline(phys,extra)&&phys.eof()&&!getline(tr,extra)&&tr.eof(),"file trailer");
    relay.finish();
}
int main()try{
    trace_lane(1);trace_lane(3);return 0;
}catch(const exception& e){cerr<<e.what()<<endl;return 1;}
