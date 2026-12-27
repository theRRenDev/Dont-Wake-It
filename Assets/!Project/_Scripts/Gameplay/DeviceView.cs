using UnityEngine;

// Runs a device's motion, glow and sound while its button is held.
[RequireComponent(typeof(AudioSource))]
public class DeviceView : MonoBehaviour
{
    [Header("Button")]
    [SerializeField] private PlayerController player;
    [SerializeField] private Device button;
    [SerializeField] private Transform buttonCap;
    [Tooltip("How far the button sinks, in meters.")]
    [SerializeField, Min(0f)] private float pressDepth = 0.035f;
    [SerializeField] private AudioSource clickSource;

    [Header("Motion")]
    [Tooltip("Seconds the device needs to reach full power or to stop.")]
    [SerializeField, Min(0.01f)] private float powerTime = 0.3f;
    [Tooltip("Parts that turn around their own pivots. Can be empty.")]
    [SerializeField] private Transform[] turningParts;
    [SerializeField] private Vector3 turnAxis = Vector3.forward;
    [SerializeField] private float degreesPerSecond = 360f;

    [Header("Glow")]
    [Tooltip("Can be empty when the device does not glow.")]
    [SerializeField] private Renderer glowRenderer;
    [SerializeField] private Color glowColor = Color.white;
    [SerializeField] private Light glowLight;

    private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");

    private AudioSource _audioSource;
    private MaterialPropertyBlock _glowProperties;
    private Color _offColor;
    private Vector3 _capRestPosition;
    private float _fullVolume;
    private float _fullIntensity;
    private float _power;
    private bool _wasHeld;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();

        if (player == null || button == null || buttonCap == null || clickSource == null)
        {
            Debug.LogError("A required reference is not assigned.", this);
            enabled = false;
            return;
        }

        _capRestPosition = buttonCap.localPosition;
        _fullVolume = _audioSource.volume;
        _glowProperties = new MaterialPropertyBlock();
        if (glowRenderer != null) _offColor = glowRenderer.sharedMaterial.GetColor(BaseColor);
        if (glowLight != null) _fullIntensity = glowLight.intensity;
        ApplyPower();
    }

    private void Update()
    {
        bool isHeld = player.HeldDevice == button.Type;
        if (isHeld && !_wasHeld) clickSource.Play();
        _wasHeld = isHeld;
        if (!isHeld && _power <= 0f) return;

        _power = Mathf.MoveTowards(_power, isHeld ? 1f : 0f, Time.deltaTime / powerTime);
        ApplyPower();

        if (isHeld && !_audioSource.isPlaying) _audioSource.Play();
        if (_power <= 0f) _audioSource.Stop();
    }

    private void ApplyPower()
    {
        buttonCap.localPosition = _capRestPosition + Vector3.down * (pressDepth * _power);
        _audioSource.volume = _fullVolume * _power;

        foreach (Transform part in turningParts)
            part.Rotate(turnAxis, degreesPerSecond * _power * Time.deltaTime, Space.Self);

        if (glowLight != null) glowLight.intensity = _fullIntensity * _power;
        if (glowRenderer == null) return;

        _glowProperties.SetColor(BaseColor, Color.Lerp(_offColor, glowColor, _power));
        glowRenderer.SetPropertyBlock(_glowProperties);
    }
}
