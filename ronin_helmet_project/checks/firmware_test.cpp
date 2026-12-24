// host-side simulation of the sketch: fake clock, servos, memory, button with contact bounce, and power cuts
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <algorithm>
#include <vector>
typedef unsigned char byte; using std::min; using std::max;
#define constrain(x,a,b) ((x)<(a)?(a):((x)>(b)?(b):(x)))
#define F(x) x
enum {LOW,HIGH,INPUT_PULLUP,OUTPUT};
static unsigned long long T=0; static unsigned int T0=0; struct UL{}; static unsigned int ms32(){return (unsigned int)(T+T0);}
#define millis ms32
#define long int
static bool pressed=false; static int fan=0; static std::string out; static std::string in;
static void delay(unsigned d){T+=d;} static int digitalRead(int){return pressed?LOW:HIGH;} static void digitalWrite(int,int v){fan=v;} static void pinMode(int,int){}
static byte mem[1024]; static int writes[1024];
struct EE{ byte read(int a){return mem[a];} void update(int a,byte v){if(mem[a]!=v){mem[a]=v;writes[a]++;}} template<class X>void get(int a,X&x){memcpy(&x,mem+a,sizeof x);} template<class X>void put(int a,const X&x){for(size_t i=0;i<sizeof x;i++)update(a+i,((const byte*)&x)[i]);} } EEPROM;
struct SP{ void begin(int){} void print(const char*s){out+=s;} void print(int v){out+=std::to_string(v);} void println(const char*s){out+=s;out+="\n";} int available(){return in.size();} int read(){int c=in[0];in.erase(0,1);return c;} } Serial;
struct Servo{ int u=1500; bool a=false; void attach(int,int,int){a=true;} void detach(){a=false;} void writeMicroseconds(int v){u=v;} };
#include "sketch.inc"
#undef long
static int bad=0; static double maxv=0,maxdiff=0; static long checks=0;
#define CHECK(c,msg) do{checks++; if(!(c)){ if(bad++<12) printf("  FAIL at %.2f s: %s\n",T/1000.,msg);} }while(0)
static double degOf(int s,int u){ double a=us[s][0],m=us[s][1],o=us[s][2]; bool up=o>a; double t=up?u:-u; if(!up){a=-a;m=-m;o=-o;} return t<m?43.8*(t-a)/(m-a):43.8+81.2*(t-m)/(o-m); }
static void run(int ms,bool watch=true){ for(int i=0;i<ms;i++){ static double pd[2]; static bool pa=false; static unsigned long long pt=0; loop(); T++; if(T%20==0){ double d[2]={degOf(0,servo[0].u),degOf(1,servo[1].u)}; CHECK(servo[0].a==servo[1].a,"only one servo powered"); for(int s=0;s<2;s++)CHECK(servo[s].u>=500&&servo[s].u<=2500,"pulse out of range");
   if(watch&&servo[0].a&&pa&&T-pt==20&&!soft){ double v=fabs(d[0]-pd[0])/.02; maxv=max(maxv,v); CHECK(v<=STYLE[style].speed*1.1+12,"moves too fast"); maxdiff=max(maxdiff,fabs(d[0]-d[1])); CHECK(fabs(d[0]-d[1])<.5,"left and right differ"); } pd[0]=d[0];pd[1]=d[1];pa=servo[0].a;pt=T; } } }
static void press(int hold){ for(int i=0;i<6;i++){pressed=rand()%2;run(1+rand()%3);} pressed=true;run(hold);for(int i=0;i<6;i++){pressed=rand()%2;run(1+rand()%3);} pressed=false;run(40);}
extern void resetVars();
static void boot(){ servo[0]=Servo();servo[1]=Servo(); ready=powered=setupMode=wantOpen=false; fansOn=atEnd=true; pos=vel=goal=0; lastStep=pauseFrom=endSince=softFrom=0; pausing=soft=restShut=false; picked=point=style=blinks=0; setup(); }
static double at(){return degOf(0,servo[0].u);}
int main(){ srand(7); memset(mem,255,sizeof mem);
 puts("1 new board, never set up"); boot(); run(3000,false); CHECK(!servo[0].a,"moves before set-up"); press(100); run(3000,false); CHECK(!servo[0].a,"moves before set-up on a press"); 
 puts("2 setting up over USB"); in="k"; run(300,false); CHECK(servo[0].a,"not powered in set-up"); in="r>>"; run(200,false); in="l<"; run(200,false); CHECK(us[0][0]==806+44&&us[1][0]==2194-22,"trim wrong"); in="o"; run(7000,false); CHECK(pos==125,"did not reach open"); in="r+"; run(100,false); CHECK(us[0][2]==2200,"open trim wrong"); in="s"; run(100,false); CHECK(!servo[0].a,"still powered after saving"); press(100); run(2000,false); CHECK(!servo[0].a,"moves before restart"); boot(); CHECK(ready,"set-up not kept"); run(2500);
 puts("   bad numbers must be refused"); in="k";run(200,false);for(int i=0;i<40;i++)in+=">";run(400,false);in="s";run(100,false);CHECK(out.find("not saved")!=std::string::npos,"saved bad numbers");in="x";run(100,false);boot();CHECK(ready,"good numbers lost");CHECK(us[0][0]==850,"wrong numbers after refusing");run(2500);
 puts("3 open and close"); CHECK(servo[0].a&&at()<1,"not held closed"); press(100); unsigned long long t=T; while(!atEnd&&T-t<9000)run(1); printf("   opens in %.2f s\n",(T-t)/1000.); CHECK(fabs(at()-125)<.5,"not open"); CHECK(mem[0]==OPENED,"state not saved"); run(20000); CHECK(servo[0].a&&fabs(at()-125)<.5,"does not stay open"); press(100); t=T; while(!atEnd&&T-t<9000)run(1); printf("   closes in %.2f s\n",(T-t)/1000.); CHECK(at()<.5&&mem[0]==CLOSED,"not closed"); run(5000); CHECK(servo[0].a,"lets go when closed");
 puts("4 press while it moves turns it round"); for(int k=0;k<200;k++){ press(60); run(rand()%1500); press(60); int g=wantOpen; run(4000); CHECK(atEnd&&fabs(at()-(g?125:0))<.5,"wrong end after turning round"); }
 if(wantOpen){press(60);run(4000);}
 puts("5 long press: fans only"); int f=fansOn; press(1200); CHECK(fansOn!=f&&atEnd&&at()<.5,"long press wrong"); press(1200); CHECK(fansOn==f,"fans not back");
 puts("   holding on for 3 s: next opening style; all four open and close"); for(int k=0;k<4;k++){ int st=style,f2=fansOn; press(3300); run(3000); CHECK(style==(st+1)%4,"style did not change"); CHECK(fansOn==f2&&fan==fansOn,"style change left the fans wrong"); CHECK(atEnd&&at()<.5,"style change moved the face"); press(80); t=T; while(!atEnd&&T-t<9000)run(1); double a1=(T-t)/1000.; CHECK(fabs(at()-125)<.5,"style does not open"); press(80); t=T; while(!atEnd&&T-t<9000)run(1); printf("   style %d: opens in %.2f s, closes in %.2f s\n",style+1,a1,(T-t)/1000.); CHECK(at()<.5,"style does not close"); } boot(); CHECK(style==0,"style not kept"); run(2500);
 puts("   resting when shut"); in="h"; run(1500); CHECK(!servo[0].a,"does not rest"); press(80); run(5000); CHECK(servo[0].a&&fabs(at()-125)<.5,"does not open from rest"); press(80); run(6000); CHECK(!servo[0].a&&mem[0]==CLOSED,"does not rest after closing"); boot(); CHECK(restShut,"rest setting lost"); run(4000); CHECK(!servo[0].a,"does not rest after switch-on"); in="h"; run(100); CHECK(servo[0].a,"does not hold again"); run(500);
 puts("6 left open: warns, then closes itself"); press(80); run(4000); int ch=0,pf=fan; for(int i=0;i<267000;i++){run(1);if(fan!=pf){ch++;pf=fan;}} CHECK(ch==0,"fans pulse too early"); for(int i=0;i<34000;i++){run(1);if(fan!=pf){ch++;pf=fan;}} CHECK(ch>40,"no warning"); run(4000); CHECK(atEnd&&at()<.5,"did not close after the limit"); CHECK(fan==fansOn,"fans left in the wrong state");
 puts("7 power cut at 400 random moments"); for(int k=0;k<400;k++){ press(60); run(rand()%3500); bool wasClosed=mem[0]==CLOSED; boot(); if(!wasClosed){run(3000);CHECK(!servo[0].a,"moves by itself after a cut");press(60);run(2500);CHECK(servo[0].a&&fabs(at()-125)<.5,"does not open after a cut");} else {run(2500);CHECK(servo[0].a&&at()<.5,"not held closed after a cut");} CHECK(ready,"set-up lost in a cut"); if(wantOpen){press(60);run(4000);} CHECK(atEnd&&at()<.5,"not closed again"); }
 puts("8 clock roll-over after 49 days"); T0=0xFFFFFFFFu-(unsigned)T-1500; press(60); run(4000); CHECK(atEnd&&fabs(at()-125)<.5,"roll-over: not open"); press(60); run(4000); CHECK(atEnd&&at()<.5,"roll-over: not closed");
 puts("9 button held at switch-on, damaged memory"); pressed=true; boot(); run(3000); CHECK(at()<.5,"held button moves it"); pressed=false; run(100); CHECK(at()<.5&&atEnd,"release moves it"); mem[20]^=8; boot(); run(2000,false); press(60); run(2000,false); CHECK(!servo[0].a,"moves with damaged numbers");
 int w=0; for(int i=0;i<1024;i++)w=max(w,writes[i]); printf("%ld checks, %d failed; top speed %.0f deg/s; largest left-right difference %.2f deg; most writes to one memory cell %d\n",checks,bad,maxv,maxdiff,w); return bad>0; }
