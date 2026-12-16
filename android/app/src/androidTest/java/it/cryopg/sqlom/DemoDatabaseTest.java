package it.cryopg.sqlom;

import org.junit.Test;
import static org.junit.Assert.*;

public final class DemoDatabaseTest {
    @Test public void testFilterAndPlan() {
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
