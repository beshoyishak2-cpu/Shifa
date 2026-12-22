package com.sari3.app;

/**
 * اختبار منطق التتبع على الكمبيوتر (مش محتاج أندرويد).
 * بيتشغّل في البناء: javac SareeTrackCore.java SareeTrackCoreTest.java && java com.sari3.app.SareeTrackCoreTest
 */
public final class SareeTrackCoreTest {

    private static int failed = 0;
    private static int passed = 0;

    private static void check(boolean ok, String what) {
        if (ok) {
            passed++;
        } else {
            failed++;
            System.out.println("FAIL: " + what);
        }
    }

    public static void main(String[] args) {
        firstPointSendsImmediately();
        smallMoveInsideTheGapIsHeld();
        movementInsideTheGapIsKeptAndSentAtTheCap();
        twentySecondHeartbeatSendsWhenNotMoving();
        offlineQueueKeepsOrderAndCap();
        serializeRestoreRoundTrip();
        badCoordinatesAreRejected();
        jsonBodyIsValid();
        distanceMath();

        System.out.println("passed " + passed + ", failed " + failed);
        if (failed > 0) System.exit(1);
    }

    // خط عرض ٢٧.٧٣٥ (ملوي): ٠.٠٠٠١ درجة ≈ ١١ متر
    private static final double LAT = 27.7350;
    private static final double LNG = 30.8410;

    private static void firstPointSendsImmediately() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 200);
        check(core.onLocation(LAT, LNG, 6.0, 1000L), "أول نقطة بتتبعت على طول");
        check(core.queueSize() == 1, "أول نقطة بتبقى في الطابور لحد ما تتأكد");
    }

    private static void smallMoveInsideTheGapIsHeld() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 200);
        core.onLocation(LAT, LNG, 6.0, 1000L);
        core.markSent();
        boolean sent = core.onLocation(LAT + 0.0005, LNG, 6.0, 6000L); // ~٥٥ متر
        check(!sent, "حركة ٥٥ متر جوه الـ٢٠ ثانية مش بتبعت");
        check(core.queueSize() == 0, "الحركة الصغيرة مش بتتراكم في الطابور");
    }

    private static void movementInsideTheGapIsKeptAndSentAtTheCap() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 200);
        core.onLocation(LAT, LNG, 6.0, 1000L);
        core.markSent();
        boolean sent = core.onLocation(LAT + 0.0015, LNG, 6.0, 8000L); // ~١٦٦ متر
        check(!sent, "حركة ١٦٦ متر جوه الـ٢٠ ثانية بتستنى السقف الزمني");
        check(core.queueSize() == 1, "الحركة الكبيرة بتتحفظ في الطابور");
        boolean now = core.onLocation(LAT + 0.0016, LNG, 6.0, 21000L);
        check(now, "أول ما الـ٢٠ ثانية تخلص بنبعت");
        check(core.queueSize() == 2, "المتراكم والنقطة الجديدة الاتنين في الطابور");
        String first = SareeTrackCore.bodyFor(core.head());
        check(first.contains(String.valueOf(LAT + 0.0015)), "أقدم نقطة بتتبعت الأول");
        core.markSent();
        check(core.queueSize() == 1, "بعد الإرسال النقطة بتتشال من الطابور");
    }

    private static void twentySecondHeartbeatSendsWhenNotMoving() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 200);
        core.onLocation(LAT, LNG, 6.0, 1000L);
        core.markSent();
        check(!core.onLocation(LAT, LNG, 6.0, 12000L), "واقف في مكانه جوه الـ٢٠ ثانية: مفيش إرسال");
        check(core.queueSize() == 0, "مفيش نقطة متراكمة وهو واقف");
        check(core.onLocation(LAT, LNG, 6.0, 22000L), "بعد ٢٠ ثانية بنبعت نبضة");
    }

    private static void offlineQueueKeepsOrderAndCap() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 3);
        core.onLocation(LAT, LNG, 6.0, 1000L);
        // النت قطع: النقط بتتراكم من غير ما تتشال
        for (int i = 1; i <= 6; i++) {
            core.onLocation(LAT + 0.002 * i, LNG, 6.0, 1000L + 21000L * i);
        }
        check(core.queueSize() == 3, "الطابور محدود بـ٣ نقط عشان الذاكرة متكبرش");
        String head = SareeTrackCore.bodyFor(core.head());
        check(head.contains(String.valueOf(LAT + 0.002 * 4)), "أقدم نقطة موجودة هي اللي بتتبعت الأول");
        core.markSent();
        core.markSent();
        core.markSent();
        check(core.queueSize() == 0, "الطابور بيفضى بعد ما الإرسال ينجح");
    }

    private static void serializeRestoreRoundTrip() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 200);
        core.onLocation(LAT, LNG, 6.0, 1000L);
        core.onLocation(LAT + 0.002, LNG, null, 25000L);
        String saved = core.serialize();
        SareeTrackCore restored = new SareeTrackCore(100, 20000, 200);
        restored.restore(saved);
        check(restored.queueSize() == 2, "النقط المتراكمة بترجع بعد إعادة تشغيل الخدمة");
        check(restored.serialize().equals(saved), "التخزين والاسترجاع بيمشوا زي بعض");
        restored.restore("نقطة تالفة;;123|abc|30.8|");
        check(restored.queueSize() == 0, "التخزين التالف بيتجاهل من غير ما يوقع الخدمة");
    }

    private static void badCoordinatesAreRejected() {
        SareeTrackCore core = new SareeTrackCore(100, 20000, 200);
        check(!core.onLocation(Double.NaN, LNG, null, 1000L), "إحداثيات مش رقم بتترفض");
        check(!core.onLocation(LAT, 200d, null, 1000L), "خط طول مستحيل بيترفض");
        check(core.queueSize() == 0, "مفيش نقط وحشة بتتحفظ");
    }

    private static void jsonBodyIsValid() {
        SareeTrackCore.Point point = new SareeTrackCore.Point(1000L, LAT, LNG, 7.5);
        String body = SareeTrackCore.bodyFor(point);
        check(body.startsWith("{") && body.endsWith("}"), "الجسم JSON");
        check(body.contains("\"p_latitude\":" + LAT), "خط العرض في الجسم");
        check(body.contains("\"p_accuracy_m\":7.5"), "الدقة في الجسم");
        String noAcc = SareeTrackCore.bodyFor(new SareeTrackCore.Point(1L, LAT, LNG, null));
        check(noAcc.contains("\"p_accuracy_m\":null"), "الدقة الغايبة بتبقى null");
    }

    private static void distanceMath() {
        double metres = SareeTrackCore.metresBetween(LAT, LNG, LAT + 0.0009, LNG);
        check(metres > 95 && metres < 105, "٠.٠٠٠٩ درجة ≈ ١٠٠ متر، طلع " + Math.round(metres));
        check(SareeTrackCore.metresBetween(LAT, LNG, LAT, LNG) == 0d, "نفس النقطة = صفر");
    }
}
