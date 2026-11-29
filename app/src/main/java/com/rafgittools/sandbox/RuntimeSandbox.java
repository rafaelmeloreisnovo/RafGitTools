package com.rafgittools.sandbox;

import java.util.regex.Pattern;

/** Local, bounded operations only. No shell, network, reflection or model calls. */
public final class RuntimeSandbox {
    private static final Pattern REL = Pattern.compile("RELATIONS [0-9]{1,7}");
    private static final Pattern XOR = Pattern.compile("XOR [0-9a-fA-F]{8} [0-9a-fA-F]{8}");
    private RuntimeSandbox() {}

    public static String execute(String request) {
        if (request == null || request.length() > 64) throw new IllegalArgumentException("INVALID_REQUEST");
        if (REL.matcher(request).matches()) {
            long n = Long.parseLong(request.substring(10));
            if (n > 1048576L) throw new IllegalArgumentException("BUDGET_EXCEEDED");
            return "RELATIONS cardinality=" + (n * (n - 1L)) + "; not executed pair count";
        }
        if (XOR.matcher(request).matches()) {
            long a = Long.parseLong(request.substring(4, 12), 16);
            long b = Long.parseLong(request.substring(13, 21), 16);
            return "XOR value=" + Long.toHexString(a ^ b);
        }
        throw new IllegalArgumentException("OPERATION_NOT_ALLOWLISTED");
    }
}
