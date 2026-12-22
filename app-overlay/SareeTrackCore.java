package com.sari3.app;

import java.util.ArrayList;

/**
 * منطق التتبع: إمتى نبعت نقطة، وإزاي نحتفظ بالنقط اللي ما اتبعتتش لما النت يقطع.
 *
 * الكلاس ده مش فيه أي حاجة من أندرويد (لا Service ولا Location ولا JSON)
 * عشان يتجرب على الكمبيوتر في البناء: app-overlay/SareeTrackCoreTest.java.
 *
 * القواعد:
 *  - أول نقطة بتتبعت على طول.
 *  - بعد كده مفيش إرسال أسرع من كل ٢٠ ثانية.
 *  - لو المندوب اتحرك ١٠٠ متر أو أكتر وهو جوه الـ٢٠ ثانية، النقطة بتتحفظ وتتبعت أول ما الـ٢٠ ثانية تخلص.
 *  - لو عدّت ٢٠ ثانية من غير حركة كفاية، بنبعت آخر موقع برضه (نبضة) عشان خريطة العميل متبقاش واقفة.
 */
public final class SareeTrackCore {

    public static final class Point {
        public final long ts;
        public final double lat;
        public final double lng;
        public final Double accuracy;

        public Point(long ts, double lat, double lng, Double accuracy) {
            this.ts = ts;
            this.lat = lat;
            this.lng = lng;
            this.accuracy = accuracy;
        }
    }

    private final double distanceMetres;
    private final long minGapMs;
    private final int maxQueue;

    private final ArrayList<Point> queue = new ArrayList<>();
    private long lastSentAt = 0L;
    private Double lastLat = null;
    private Double lastLng = null;

    public SareeTrackCore(double distanceMetres, long minGapMs, int maxQueue) {
        this.distanceMetres = distanceMetres <= 0 ? 100d : distanceMetres;
        this.minGapMs = minGapMs <= 0 ? 20000L : minGapMs;
        this.maxQueue = maxQueue <= 0 ? 200 : maxQueue;
    }

    public double distanceMetres() {
        return distanceMetres;
    }

    public long minGapMs() {
        return minGapMs;
    }

    /** المسافة بالمتر بين نقطتين (هافرساين). */
    public static double metresBetween(double lat1, double lon1, double lat2, double lon2) {
        double earth = 6371000d;
        double p1 = Math.toRadians(lat1);
        double p2 = Math.toRadians(lat2);
        double dp = Math.toRadians(lat2 - lat1);
        double dl = Math.toRadians(lon2 - lon1);
        double a = Math.sin(dp / 2) * Math.sin(dp / 2)
                + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) * Math.sin(dl / 2);
        return 2 * earth * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    }

    /**
     * بتضيف النقطة للطابور وبتقول هل نبعت دلوقتي.
     * النقط اللي مش بتتبعت بتفضل في الطابور وبتتبعت كلها بالترتيب أول ما الإرسال يسمح.
     */
    public boolean onLocation(double lat, double lng, Double accuracy, long now) {
        if (!isFinite(lat) || !isFinite(lng)) return false;
        if (Math.abs(lat) > 90d || Math.abs(lng) > 180d) return false;

        Point point = new Point(now, lat, lng, accuracy);

        if (lastSentAt == 0L) {
            push(point);
            lastSentAt = now;
            lastLat = lat;
            lastLng = lng;
            return true;
        }

        boolean gapOpen = now - lastSentAt >= minGapMs;
        boolean movedEnough = lastLat == null || lastLng == null
                || metresBetween(lastLat, lastLng, lat, lng) >= distanceMetres;

        if (!gapOpen) {
            // لسه بدري على الإرسال: بنحفظ النقطة بس لو الحركة تستاهل
            if (movedEnough) push(point);
            return false;
        }

        // عدّت الـ٢٠ ثانية: بنبعت آخر موقع (نبضة) والنقط المتراكمة معاه
        push(point);
        lastSentAt = now;
        lastLat = lat;
        lastLng = lng;
        return true;
    }

    private void push(Point point) {
        while (queue.size() >= maxQueue) queue.remove(0);
        queue.add(point);
    }

    public Point head() {
        return queue.isEmpty() ? null : queue.get(0);
    }

    public void markSent() {
        if (!queue.isEmpty()) queue.remove(0);
    }

    public int queueSize() {
        return queue.size();
    }

    public void clear() {
        queue.clear();
    }

    /** تخزين بسيط بدون مكتبات: ts|lat|lng|accuracy;... */
    public String serialize() {
        StringBuilder sb = new StringBuilder();
        for (Point p : queue) {
            if (sb.length() > 0) sb.append(';');
            sb.append(p.ts).append('|').append(p.lat).append('|').append(p.lng).append('|')
                    .append(p.accuracy == null ? "" : p.accuracy.toString());
        }
        return sb.toString();
    }

    public void restore(String raw) {
        queue.clear();
        if (raw == null) return;
        String trimmed = raw.trim();
        if (trimmed.isEmpty()) return;
        String[] parts = trimmed.split(";");
        for (String part : parts) {
            String[] fields = part.split("\\|", -1);
            if (fields.length < 4) continue;
            try {
                long ts = Long.parseLong(fields[0].trim());
                double lat = Double.parseDouble(fields[1].trim());
                double lng = Double.parseDouble(fields[2].trim());
                Double accuracy = fields[3].trim().isEmpty() ? null : Double.valueOf(fields[3].trim());
                queue.add(new Point(ts, lat, lng, accuracy));
            } catch (NumberFormatException ignored) {
                // نقطة تالفة بتتخطى، والباقي بيكمل
            }
        }
    }

    /** جسم الطلب اللي بيروح لـ set_courier_live_location */
    public static String bodyFor(Point point) {
        return "{\"p_latitude\":" + number(point.lat)
                + ",\"p_longitude\":" + number(point.lng)
                + ",\"p_heading\":null,\"p_speed_mps\":null"
                + ",\"p_accuracy_m\":" + (point.accuracy == null ? "null" : number(point.accuracy.doubleValue()))
                + "}";
    }

    private static String number(double value) {
        if (Double.isNaN(value) || Double.isInfinite(value)) return "null";
        return Double.toString(value);
    }

    private static boolean isFinite(double value) {
        return !Double.isNaN(value) && !Double.isInfinite(value);
    }
}
