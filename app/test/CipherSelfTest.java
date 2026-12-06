package com.spb.wallet.cypher;

import java.io.BufferedReader;
import java.io.FileReader;

/** Проверка Java-реализации на 931 реальном значении из демо-кошелька: decrypt + byte-exact encrypt. */
public class CipherSelfTest {

    static byte[] unhex(String s) {
        byte[] out = new byte[s.length() / 2];
        for (int i = 0; i < out.length; i++) {
            out[i] = (byte) Integer.parseInt(s.substring(i * 2, i * 2 + 2), 16);
        }
        return out;
    }

    public static void main(String[] args) throws Exception {
        CypherSession s = new NativeCypherSessionAES("123");
        BufferedReader r = new BufferedReader(new FileReader(args[0]));
        int okDec = 0, okEnc = 0, n = 0;
        String line;
        while ((line = r.readLine()) != null) {
            String[] p = line.split("\t", 4);
            if (p.length < 4) {
                continue;
            }
            n++;
            byte[] blob = unhex(p[2]);
            String expected = p[3].replace("\\n", "\n");
            String got = s.b(blob);
            if (expected.equals(got)) {
                okDec++;
            } else if (n < 8) {
                System.out.println("DEC MISMATCH " + p[0] + "." + p[1] + " got=" + got + " exp=" + expected);
            }
            byte[] re = s.a(got);
            if (re != null && java.util.Arrays.equals(re, blob)) {
                okEnc++;
            } else if (n < 8) {
                System.out.println("ENC MISMATCH " + p[0] + "." + p[1]);
            }
        }
        System.out.println("всего=" + n + " decrypt-ok=" + okDec + " byte-exact-encrypt-ok=" + okEnc);
    }
}
