package it.cryopg.sqlom;

import android.widget.Button;
import android.widget.Spinner;
import android.widget.TextView;
import androidx.test.core.app.ActivityScenario;
import org.junit.Test;
import static org.junit.Assert.*;

public final class StudioActivityTest {
    @Test public void testNativeControlsAndRecreation() {
        try (ActivityScenario<MainActivity> scenario = ActivityScenario.launch(MainActivity.class)) {
            scenario.onActivity(activity -> {
                Spinner status = activity.findViewById(R.id.status_filter);
                Button run = activity.findViewById(R.id.run_query);
                Button explain = activity.findViewById(R.id.explain_query);
                TextView output = activity.findViewById(R.id.query_output);
                assertTrue(output.getText().toString().contains("CryoPG-Routines"));
                status.setSelection(1);
                run.performClick();
                assertFalse(output.getText().toString().contains("CryoPG-Routines"));
                explain.performClick();
                assertFalse(output.getText().toString().isEmpty());
            });
            scenario.recreate();
            scenario.onActivity(activity -> {
                TextView output = activity.findViewById(R.id.query_output);
                assertTrue(output.getText().toString().contains("CryoPGSQL"));
            });
        }
    }
}
