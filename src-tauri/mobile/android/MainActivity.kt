package __PACKAGE__

import android.os.Bundle
import android.view.View
import androidx.activity.enableEdgeToEdge
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.updatePadding

/**
 * Tauri 模板的 MainActivity 直接调用了 enableEdgeToEdge()，
 * 这会让 WebView 内容画到状态栏 / 导航栏 / 刘海后面（与系统版本无关，
 * 所以 Android 13 也一样）。这里在内容根视图上加 system bar + cutout + IME
 * 的 inset 内边距，让页面回到「状态栏下面开始、导航栏上面结束」的正常布局。
 */
class MainActivity : TauriActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    enableEdgeToEdge()
    super.onCreate(savedInstanceState)

    val content = findViewById<View>(android.R.id.content)
    ViewCompat.setOnApplyWindowInsetsListener(content) { view, insets ->
      val bars = insets.getInsets(
        WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
      )
      val ime = insets.getInsets(WindowInsetsCompat.Type.ime())
      view.updatePadding(
        left = bars.left,
        top = bars.top,
        right = bars.right,
        bottom = maxOf(bars.bottom, ime.bottom),
      )
      insets
    }
    ViewCompat.requestApplyInsets(content)
  }
}
