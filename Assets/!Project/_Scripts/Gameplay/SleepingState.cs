using UnityEngine;

// Lets the egg rest, then starts the next symptom.
public class SleepingState : IEggState
{
    private readonly Egg _egg;
    private float _remainingTime;

    public SleepingState(Egg egg)
    {
        _egg = egg;
    }

    public void Enter()
    {
        _remainingTime = _egg.Config.GetRandomRestDuration(_egg.ElapsedTime);
        _egg.SetTreatment(0f, 0f);
        Debug.Log("The egg is sleeping");
    }

    public void Tick(DeviceType heldDevice, float deltaTime)
    {
        _remainingTime -= deltaTime;
        if (_remainingTime <= 0f) _egg.ChangeState(CreateNextSymptom());
    }

    public void Exit()
    {
        Debug.Log("The egg woke up");
    }

    private IEggState CreateNextSymptom()
    {
        switch (_egg.SymptomPicker.PickNext())
        {
            case DeviceType.Heater: return new ColdState(_egg);
            case DeviceType.Fan: return new HotState(_egg);
            default: return new AgitatedState(_egg);
        }
    }
}
