package it.cryopg.sqlom;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.widget.*;
import android.view.ViewGroup;
import android.view.View;

public final class MainActivity extends Activity {
    private DemoDatabase database;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        database = new DemoDatabase();
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        int pad = (int)(16 * getResources().getDisplayMetrics().density);
        layout.setPadding(pad,pad,pad,pad);
        layout.setBackgroundColor(Color.rgb(13,25,39));
        TextView title = new TextView(this);
        title.setText("SQL-OM • Native Database Studio");
        title.setTextSize(24);
        title.setTextColor(Color.rgb(103,232,249));
        layout.addView(title);
        TextView note = new TextView(this);
        note.setText("Offline SQLite demo · fixed read-only queries");
        layout.addView(note);
        Spinner filter = new Spinner(this);
        filter.setId(R.id.status_filter);
        String[] values = {"all","active","planned"};
        filter.setAdapter(new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,values));
        filter.setContentDescription("Project status");
        layout.addView(filter);
        Button run = new Button(this); run.setText("Run query"); run.setId(R.id.run_query);
        Button explain = new Button(this); explain.setText("Explain"); explain.setId(R.id.explain_query);
        layout.addView(run); layout.addView(explain);
        TextView output = new TextView(this);
        output.setId(R.id.query_output);
        output.setTextIsSelectable(true);
        output.setTextColor(Color.WHITE);
        output.setText(database.projects("all"));
        ScrollView scroll = new ScrollView(this);
        scroll.addView(output);
        layout.addView(scroll,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,0,1));
        run.setOnClickListener(v -> output.setText(database.projects((String)filter.getSelectedItem())));
        explain.setOnClickListener(v -> output.setText(database.plan()));
        setContentView(layout);
    }
    @Override protected void onDestroy() {
        if (database != null) database.close();
        super.onDestroy();
    }
}
