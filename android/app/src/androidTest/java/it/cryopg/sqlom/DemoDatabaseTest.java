package it.cryopg.sqlom;

import junit.framework.TestCase;

public final class DemoDatabaseTest extends TestCase {
    public void testFilterAndPlan() {
        try (DemoDatabase db = new DemoDatabase()) {
            assertTrue(db.projects("all").contains("CryoPG-Routines"));
            assertFalse(db.projects("active").contains("CryoPG-Routines"));
            assertTrue(db.projects("planned").contains("CryoPG-Routines"));
            assertFalse(db.plan().isEmpty());
            try {
                db.projects("' OR 1=1 --");
                fail("Filter must be rejected");
            } catch (IllegalArgumentException expected) { }
        }
    }
}
