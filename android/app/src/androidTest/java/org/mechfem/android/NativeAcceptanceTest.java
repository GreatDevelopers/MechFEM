package org.mechfem.android;

import android.Manifest;
import android.content.pm.PackageManager;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebView;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import static org.junit.Assert.*;

/** Exercises actual packaged assets, Android WebView and Python worker, not a mock. */
@RunWith(AndroidJUnit4.class)
public class NativeAcceptanceTest {
    private static WebView web(View view) {
        if (view instanceof WebView) return (WebView)view;
        if (view instanceof ViewGroup) {
            ViewGroup group=(ViewGroup)view;
            for (int i=0;i<group.getChildCount();i++) {
                WebView found=web(group.getChildAt(i));
                if (found!=null) return found;
            }
        }
        return null;
    }

    private static String evaluate(ActivityScenario<MainActivity> scenario,String script) throws Exception {
        CountDownLatch done=new CountDownLatch(1);
        AtomicReference<String> result=new AtomicReference<>();
        scenario.onActivity(activity->{
            WebView web=web(activity.findViewById(android.R.id.content));
            assertNotNull(web);
            web.evaluateJavascript(script,value->{result.set(value);done.countDown();});
        });
        assertTrue("WebView evaluation timed out",done.await(15,TimeUnit.SECONDS));
        return result.get();
    }

    private static String awaitResult(ActivityScenario<MainActivity> scenario,String expression,long ms) throws Exception {
        long end=android.os.SystemClock.elapsedRealtime()+ms;
        String value=null;
        do {
            value=evaluate(scenario,expression);
            if(value!=null && !value.equals("null") && !value.equals("false") && !value.equals("\"pending\""))return value;
            Thread.sleep(250);
        }while(android.os.SystemClock.elapsedRealtime()<end);
        fail("WebView result not ready: "+value);
        return value;
    }

    @Test public void actualBilingualUiAndPythonBridge() throws Exception {
        try(ActivityScenario<MainActivity> scenario=ActivityScenario.launch(MainActivity.class)) {
            scenario.onActivity(activity->{
                WebView w=web(activity.findViewById(android.R.id.content));
                assertNotNull(w);
                assertTrue(w.getSettings().getBlockNetworkLoads());
                assertFalse(w.getSettings().getAllowFileAccess());
                assertEquals(PackageManager.PERMISSION_DENIED,activity.checkSelfPermission(Manifest.permission.INTERNET));
            });
            assertEquals("true",awaitResult(scenario,
                "typeof engine==='function' && typeof solve==='function' && !!document.getElementById('verification')",60000));
            evaluate(scenario,"window.__mfemNative='pending'; (async()=>{try{"+
                "const welcome=document.getElementById('welcome');if(welcome&&welcome.open)document.getElementById('begin').click();"+
                "const data=model('beam',[node(0,0,3),node(2,0,0,0,-10)],[bar(0,1)]);"+
                "if(Math.abs(solve(data).peaks.stress-25)>1e-6)throw Error('stress');"+
                "const evidence=await engine({action:'verification',case:'cantilever-tip'});"+
                "if(evidence.rows.length!==4||evidence.rows.slice(0,3).some(r=>r.status!=='pass')||evidence.rows[3].status!=='unsupported')throw Error('verification');"+
                "const modal=await engine({action:'modal',model:data,rho:7850});"+
                "if(!modal.hz.length||!(modal.hz[0]>0))throw Error('modal');"+
                "window.__mfemNative='passed';"+
                "}catch(e){window.__mfemNative='failed:'+e.message;}})();true");
            assertEquals("\"passed\"",awaitResult(scenario,"window.__mfemNative",90000));
            String originalLanguage=evaluate(scenario,"document.documentElement.lang");
            String targetLanguage=originalLanguage.equals("\"en\"")?"fa":"en";
            evaluate(scenario,"document.getElementById('language').click();true");
            assertEquals("true",awaitResult(scenario,
                "document.documentElement.lang==='"+targetLanguage+"' && typeof engine==='function' && !!document.getElementById('verification')",60000));
        }
    }
}
