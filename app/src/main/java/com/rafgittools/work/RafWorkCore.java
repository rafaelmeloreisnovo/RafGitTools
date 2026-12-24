package com.rafgittools.work;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;

/** Bounded declarative compiler: data only, never executes downloaded code. */
public final class RafWorkCore {
    private RafWorkCore() {}
    public static final int MAX_FILE=256*1024, MAX_TOTAL=4*1024*1024, MAX_MODULES=32;
    public static final class Module {
        public final String id,name,sha; public final int bytes;
        Module(String i,String n,int b,String h){id=i;name=n;bytes=b;sha=h;}
    }
    public static final class Plan {
        public final String hash; public final List<Module> modules;
        Plan(String h,List<Module> m){hash=h;modules=Collections.unmodifiableList(new ArrayList<>(m));}
    }
    private static void req(boolean ok){if(!ok)throw new IllegalArgumentException("BLOCKED_WORK_CONTRACT");}
    public static String hash(byte[] b){try{byte[] d=MessageDigest.getInstance("SHA-256").digest(b);StringBuilder s=new StringBuilder(64);for(byte v:d)s.append(String.format(Locale.ROOT,"%02x",v&255));return s.toString();}catch(Exception e){throw new IllegalStateException("BLOCKED_HASH",e);}}
    private static String[] lines(byte[] b){req(b!=null&&b.length>0&&b.length<=MAX_FILE);for(byte v:b)req(v==9||v==10||(v>=32&&v<=126));String s=new String(b,StandardCharsets.US_ASCII);req(s.endsWith("\n"));return s.substring(0,s.length()-1).split("\n",-1);}
    public static Plan compile(byte[] b){String[] l=lines(b);req(l[0].equals("RAFWORK/1")&&l.length>=2&&l.length<=MAX_MODULES+1);List<Module> out=new ArrayList<>();Set<String> ids=new HashSet<>(),names=new HashSet<>();int total=0;for(int i=1;i<l.length;i++){String[] t=l[i].split("\t",-1);req(t.length==5&&t[0].equals("GROUP_SUM")&&t[1].matches("[a-z0-9_]{1,40}")&&t[2].matches("[a-z0-9_]{1,40}\\.tsv")&&t[3].matches("[1-9][0-9]{0,5}")&&t[4].matches("[a-f0-9]{64}"));int n=Integer.parseInt(t[3]);req(n<=MAX_FILE&&total<=MAX_TOTAL-n&&ids.add(t[1])&&names.add(t[2]));total+=n;out.add(new Module(t[1],t[2],n,t[4]));}return new Plan(hash(b),out);}
    public static SortedMap<String,Long> execute(Module m,byte[] data){req(data!=null&&data.length==m.bytes&&hash(data).equals(m.sha));String[] l=lines(data);req(l.length<=50000);TreeMap<String,Long> out=new TreeMap<>();for(String row:l){String[] t=row.split("\t",-1);req(t.length==2&&t[0].matches("[A-Za-z0-9_.:|_-]{1,128}")&&t[1].matches("0|[1-9][0-9]{0,17}"));long n=Long.parseLong(t[1]);req(out.size()<4096||out.containsKey(t[0]));out.put(t[0],Math.addExact(out.getOrDefault(t[0],0L),n));}return Collections.unmodifiableSortedMap(out);}
    public static byte[] result(Plan plan,String approvedHash,Map<String,byte[]> data){req(plan.hash.equals(approvedHash)&&data.size()==plan.modules.size());StringBuilder s=new StringBuilder("RAFWORK_RESULT/1\t"+plan.hash+"\tclaim_allowed=false\n");for(Module m:plan.modules){req(data.containsKey(m.name));for(Map.Entry<String,Long> e:execute(m,data.get(m.name)).entrySet()){s.append(m.id).append('\t').append(e.getKey()).append('\t').append(e.getValue()).append('\n');req(s.length()<=MAX_FILE);}}return s.toString().getBytes(StandardCharsets.US_ASCII);}
}
