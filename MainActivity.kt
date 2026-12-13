package com.tank.tankai

import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import org.json.JSONArray
import org.json.JSONObject
import java.io.OutputStreamWriter
import java.net.HttpURLConnection
import java.net.URL
import kotlin.concurrent.thread

class MainActivity : AppCompatActivity() {

    private lateinit var chatContainer: LinearLayout
    private lateinit var scrollView: ScrollView
    private lateinit var inputField: EditText
    private lateinit var sendButton: Button

    private val messagesHistory = JSONArray().apply {
        put(JSONObject().apply {
            put("role", "system")
            put("content", "Ты — Tank AI, умный, дружелюбный и полезный искусственный интеллект. Отвечай чётко, по делу и на русском языке.")
        })
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.parseColor("#121417"))
            setPadding(24, 32, 24, 24)
        }

        val header = TextView(this).apply {
            text = "TANK AI"
            textSize = 22f
            setTypeface(null, Typeface.BOLD)
            setTextColor(Color.parseColor("#4ADE80"))
            gravity = Gravity.CENTER
            setPadding(0, 0, 0, 24)
        }
        root.addView(header)

        scrollView = ScrollView(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f
            )
        }

        chatContainer = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(8, 8, 8, 16)
        }
        scrollView.addView(chatContainer)
        root.addView(scrollView)

        val inputRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setPadding(0, 16, 0, 0)
            gravity = Gravity.CENTER_VERTICAL
        }

        inputField = EditText(this).apply {
            hint = "Спросите Tank AI..."
            setHintTextColor(Color.parseColor("#8E9297"))
            setTextColor(Color.WHITE)
            textSize = 16f
            setPadding(36, 28, 36, 28)
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#1E2229"))
                cornerRadius = 40f
            }
            layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f).apply {
                marginEnd = 16
            }
        }

        sendButton = Button(this).apply {
            text = "➤"
            textSize = 18f
            setTextColor(Color.BLACK)
            background = GradientDrawable().apply {
                setColor(Color.parseColor("#4ADE80"))
                cornerRadius = 40f
            }
            layoutParams = LinearLayout.LayoutParams(130, 120)
        }

        inputRow.addView(inputField)
        inputRow.addView(sendButton)
        root.addView(inputRow)

        setContentView(root)

        addMessageBubble("Привет! Я твой ИИ-помощник Tank AI. Задай любой вопрос!", isUser = false)

        sendButton.setOnClickListener {
            val text = inputField.text.toString().trim()
            if (text.isNotEmpty()) {
                inputField.setText("")
                addMessageBubble(text, isUser = true)
                askAI(text)
            }
        }
    }

    private fun addMessageBubble(text: String, isUser: Boolean): TextView {
        val wrapper = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = if (isUser) Gravity.END else Gravity.START
            setPadding(0, 8, 0, 8)
        }

        val bubble = TextView(this).apply {this.text = text
            textSize = 16f
            setTextIsSelectable(true)
            setTextColor(if (isUser) Color.BLACK else Color.parseColor("#F3F4F6"))
            setPadding(32, 24, 32, 24)
            maxWidth = (resources.displayMetrics.widthPixels * 0.78).toInt()
            background = GradientDrawable().apply {
                setColor(if (isUser) Color.parseColor("#4ADE80") else Color.parseColor("#252A34"))
                cornerRadius = 36f
            }
        }

        wrapper.addView(bubble)
        chatContainer.addView(wrapper)
        scrollView.post { scrollView.fullScroll(View.FOCUS_DOWN) }
        return bubble
    }

    private fun askAI(userText: String) {
        sendButton.isEnabled = false
        val typingBubble = addMessageBubble("Tank AI печатает...", isUser = false)

        messagesHistory.put(JSONObject().apply {
            put("role", "user")
            put("content", userText)
        })

        thread {
            try {
                val apiUrl = "https://" + "text.pollinations.ai" + "/openai"
                val conn = (URL(apiUrl).openConnection() as HttpURLConnection).apply {
                    requestMethod = "POST"
                    setRequestProperty("Content-Type", "application/json; charset=UTF-8")
                    connectTimeout = 30000
                    readTimeout = 30000
                    doOutput = true
                }

                val payload = JSONObject().apply {
                    put("model", "openai-fast")
                    put("messages", messagesHistory)
                }

                OutputStreamWriter(conn.outputStream, "UTF-8").use {
                    it.write(payload.toString())
                }

                val responseText = conn.inputStream.bufferedReader().use { it.readText() }
                val jsonResponse = JSONObject(responseText)
                val answer = jsonResponse
                    .getJSONArray("choices")
                    .getJSONObject(0)
                    .getJSONObject("message")
                    .getString("content")
                    .trim()

                messagesHistory.put(JSONObject().apply {
                    put("role", "assistant")
                    put("content", answer)
                })

                runOnUiThread {
                    typingBubble.text = answer
                    sendButton.isEnabled = true
                    scrollView.post { scrollView.fullScroll(View.FOCUS_DOWN) }
                }
            } catch (e: Exception) {
                runOnUiThread {
                    typingBubble.text = "Ошибка сети: ${e.localizedMessage ?: "не удалось подключиться"}"
                    sendButton.isEnabled = true
                }
            }
        }
    }
}
