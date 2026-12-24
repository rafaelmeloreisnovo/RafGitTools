package com.rafgittools.work;

import org.junit.Test;
import static org.junit.Assert.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class RafWorkCoreTest {
    private static byte[] b(String s){return s.getBytes(StandardCharsets.US_ASCII);}
    private static String row(byte[] d){return "GROUP_SUM\tunit\tdata.tsv\t"+d.length+"\t"+RafWorkCore.hash(d)+"\n";}
    private static RafWorkCore.Plan plan(byte[] d){return RafWorkCore.compile(b("RAFWORK/1\n"+row(d)));}
    private static void reject(Runnable r){try{r.run();fail("accepted invalid work");}catch(IllegalArgumentException|ArithmeticException expected){}}
    @Test public void syntheticDeterminism(){
        byte[] d=b("a\t2\nb\t4\na\t3\n"); RafWorkCore.Plan p=plan(d);
        Map<String,byte[]> m=Collections.singletonMap("data.tsv",d);
        byte[] result=RafWorkCore.result(p,p.hash,m);
        assertTrue(new String(result,StandardCharsets.US_ASCII).contains("unit\ta\t5\nunit\tb\t4\n"));
        assertArrayEquals(result,RafWorkCore.result(p,p.hash,m));
    }
    @Test public void approvalAndContentDrift(){
        byte[] d=b("a\t2\n"); RafWorkCore.Plan p=plan(d);
        reject(()->RafWorkCore.result(p,"wrong",Collections.singletonMap("data.tsv",d)));
        reject(()->RafWorkCore.result(p,p.hash,Collections.singletonMap("data.tsv",b("a\t3\n"))));
        reject(()->RafWorkCore.result(p,p.hash,Collections.emptyMap()));
    }
    @Test public void rejectOperationsPathsAndDuplicates(){
        byte[] d=b("a\t2\n");String row=row(d);
        reject(()->RafWorkCore.compile(b("RAFWORK/1\n"+row.replace("GROUP_SUM","EXEC"))));
        reject(()->RafWorkCore.compile(b("RAFWORK/1\n"+row.replace("data.tsv","../data.tsv"))));
        reject(()->RafWorkCore.compile(b("RAFWORK/1\n"+row+row)));
    }
    @Test public void rejectInvalidRowsAndOverflow(){
        for(String s:Arrays.asList("a\t-1\n","a\t01\n","a\t1","a\t1\t2\n")){
            byte[] d=b(s);RafWorkCore.Plan p=plan(d);reject(()->RafWorkCore.execute(p.modules.get(0),d));
        }
        byte[] d=b(String.join("",Collections.nCopies(10,"a\t999999999999999999\n")));
        RafWorkCore.Plan p=plan(d);reject(()->RafWorkCore.execute(p.modules.get(0),d));
    }
}
