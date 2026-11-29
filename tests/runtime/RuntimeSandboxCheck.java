import com.rafgittools.sandbox.RuntimeSandbox;
public final class RuntimeSandboxCheck {
  static int count;
  static void eq(String input,String expected){if(!RuntimeSandbox.execute(input).equals(expected))throw new AssertionError(input);count++;}
  static void reject(String input){try{RuntimeSandbox.execute(input);throw new AssertionError("accepted invalid");}catch(IllegalArgumentException e){count++;}}
  public static void main(String[] args){
    eq("RELATIONS 0","RELATIONS cardinality=0; not executed pair count");
    eq("RELATIONS 1","RELATIONS cardinality=0; not executed pair count");
    eq("RELATIONS 4096","RELATIONS cardinality=16773120; not executed pair count");
    eq("RELATIONS 1048576","RELATIONS cardinality=1099510579200; not executed pair count");
    eq("XOR ffffffff 00000000","XOR value=ffffffff");
    eq("XOR deadbeef deadbeef","XOR value=0");
    reject(null);reject("RELATIONS -1");reject("RELATIONS 1048577");reject("RELATIONS 1\nls");reject("XOR 123 123");reject("rm -rf /");reject("RELATIONS 1; ls");reject("a".repeat(65));
    System.out.println("PASS_SCOPED " + count + "/14");
  }
}
